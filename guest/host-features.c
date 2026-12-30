/* Each entry must consume its own evidence before releasing an answer. */
#include <stdio.h>
#include <string.h>
#include "features-local.h"

static int object(const char *name)
{
    unsigned char h[20];
    FILE *f = fopen(name, "rb");
    if (!f) return 0;
    size_t n = fread(h, 1, sizeof h, f);
    return !fclose(f) && n == sizeof h && !memcmp(h, "\177ELF\2\1\1", 7)
        && h[16] == 1 && !h[17] && h[18] == 62 && !h[19];
}

static int rejected(const char *name)
{
    FILE *f = fopen(name, "r");
    char buf[256];
    if (!f) return 0;
    int ok = fgets(buf, sizeof buf, f) &&
        !strcmp(buf, "binutils: noncanonical text, malformed input, or unsupported scope\n")
        && getc(f) == EOF && !ferror(f);
    return !fclose(f) && ok;
}

int main(void)
{
    char line[256], recipe[256];
    unsigned i = 0;
    int active = 1;
    FILE *f = fopen("/src/repro/choices.in", "r");
    if (!f) return 2;
    while (fgets(line, sizeof line, stdin)) {
        char *end = strchr(line, '\n');
        if (!end) return 2;
        if (*line == '\n') active = 0;
        if (!active || *line != '?') {
            if (fputs(line, stdout) < 0) return 2;
            continue;
        }
        *end = 0;
        if (i >= sizeof features / sizeof features[0] || strcmp(line+1, features[i].key)) return 2;
        const char *key = features[i].key, *proof = features[i++].proof, *value = "1";
        if (!strcmp(proof, "choice")) {
            if (!fgets(recipe, sizeof recipe, f)) return 2;
            if (!strncmp(key, "PACKAGE_", 8)) {
                if (strncmp(recipe, key, strlen(key)) || strcmp(recipe+strlen(key), "=\n")) return 2;
                value = "\"\"";
            } else if (!strcmp(key, "HAVE_AS_TLS")) {
                if (strcmp(recipe, "--enable-tls\n")) return 2;
            } else {
                char want[256];
                snprintf(want, sizeof want, "#define %s 1\n", key);
                if (strcmp(recipe, want)) return 2;
            }
        } else if (!strcmp(proof, "compression")) {
            if (!object("a19.o") || !rejected("a20.log") || !rejected("a21.log")
                || !rejected("a22.log")) return 3;
            value = !strcmp(key, "HAVE_AS_COMPRESS_DEBUG") ? "0" : "\"\"";
        } else if (strstr(proof, ".log")) {
            if (!rejected(proof)) return 3;
            value = "0";
        } else {
            if (!object(proof)) return 3;
            if (!strcmp(key, "HAVE_GAS_CFI_DIRECTIVE") && !object("a1.o")) return 3;
        }
        if (printf("%s %s\n", key, value) < 0) return 2;
    }
    return active || i != sizeof features / sizeof features[0] || ferror(stdin)
        || getc(f) != EOF || ferror(f) || fclose(f) || fflush(stdout) ? 2 : 0;
}
