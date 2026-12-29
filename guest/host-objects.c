/* Only emit a positive answer after a successful assembly and ELF check. */
#include <stdio.h>
#include <string.h>
#include "features-local.h"

int main(void)
{
    char line[256];
    unsigned i = 0;
    int active = 1;
    size_t count = sizeof features / sizeof features[0];
    while (fgets(line, sizeof line, stdin)) {
        char *end = strchr(line, '\n');
        if (!end) return 2;
        if (line[0] == '\n') active = 0;
        if (active && line[0] == '?') {
            *end = 0;
            if (i >= count || strcmp(line + 1, features[i])) return 2;
            char name[64];
            unsigned char header[20];
            snprintf(name, sizeof name, "test%u.o", i);
            FILE *f = fopen(name, "rb");
            if (!f || fread(header, 1, sizeof header, f) != sizeof header ||
                fclose(f) || memcmp(header, "\177ELF\2\1\1", 7) ||
                header[16] != 1 || header[17] || header[18] != 62 || header[19]) return 3;
            if (printf("%s 1\n", features[i++]) < 0) return 2;
        } else if (fputs(line, stdout) < 0) return 2;
    }
    return active || i != count || ferror(stdin) || fflush(stdout) ? 2 : 0;
}
