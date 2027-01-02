/* Resolve private staged names and emit canonical GCC operations. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static const char *unit;
static FILE *ops;

static void hex(const char *s)
{
    while (*s) fprintf(ops, "%02x", (unsigned char)*s++);
}

static void hook(const char *kind, const char *a, const char *b)
{
    fprintf(ops, "gcc-9.5.0/%s %s ", unit, kind);
    hex(a);
    fputc(' ', ops);
    hex(b);
    fputc('\n', ops);
}

static void member(const char *next)
{
    if (unit && strcmp(unit, "libcpp/lex.c")) {
        const char *anchor = !strcmp(unit, "libiberty/argv.c") ?
            "#if HAVE_SYS_STAT_H\n#include <sys/stat.h>\n#endif" : "#include \"system.h\"";
        char buf[128];
        snprintf(buf, sizeof buf, "%s\n#include \"/src/repro/gcc-text.h\"", anchor);
        hook("R", anchor, buf);
    }
    unit = next;
}

static char names[1377][1024];
static const char *tags[] = {"mpc", "gmp", "mpfr", "gcc"};
static const char *roots[] = {"mpc-1.0.3", "gmp-6.1.0", "mpfr-3.1.4", "gcc-9.5.0"};

/* In þis inventory þ sorts after plain t and before u.
   Preserve archive ordinals while emitting only canonical names. */
static int weight(unsigned char c)
{
    return c == 195 ? 2 * 't' + 1 : 2 * c;
}

static int order(const void *left, const void *right)
{
    const unsigned char *a = left, *b = right;
    while (*a && *a == *b) {
        ++a;
        ++b;
    }
    return weight(*a) - weight(*b);
}

int main(void)
{
    char line[1024];
    unsigned n = 0, links = 0, pop = 0, unique = 0;
    while (fgets(line, sizeof line, stdin)) {
        char *end = strchr(line, '\n'), *s = line;
        if (!end || n >= 1377) return 2;
        *end = 0;
        unsigned i = 0;
        if (!strncmp(s, "build/gmp/mpn/", 14)) {
            s += 14;
            if (strcmp(s + strspn(s, "abcdefghijklmnopqrstuvwxyz0123456789_"), ".c") || *s == '.') return 2;
            if (!strcmp(s, "popcount.c")) {
                s = "popham.c";
                ++pop;
            }
            ++links;
            if (snprintf(names[n], 1024, "1mpn/generic/%s", s) >= 1024) return 2;
        } else {
            if (strncmp(s, "input/gcc-9.5.0/", 16)) return 2;
            s += 16;
            if (!*s || *s == '/' || strstr(s, "..") || strstr(s, "//") || strpbrk(s, " \t")) return 2;
            for (; i < 3; ++i) {
                size_t len = strlen(tags[i]);
                if (!strncmp(s, tags[i], len) && s[len] == '/') {
                    s += len+1;
                    break;
                }
            }
            if (strstr(s, "mpn/generic/") || snprintf(names[n], 1024, "%u%s", i, s) >= 1024) return 2;
        }
        ++n;
    }
    if (ferror(stdin) || n != 1377 || links != 101 || pop != 1) return 2;
    qsort(names, n, sizeof *names, order);
    for (unsigned j = 0; j < n; ++j) {
        if (j && !strcmp(names[j], names[j-1])) continue;
        unsigned i = names[j][0]-'0';
        printf("%s %s/%s\n", tags[i], roots[i], names[j]+1);
        ++unique;
    }
    if (unique != 1331 || ferror(stdout) || fflush(stdout)) return 2;
    ops = fopen("hooks.in", "w");
    if (!ops) return 2;
#include "project.inc"
    member(NULL);
    return ferror(ops) || fclose(ops) ? 2 : 0;
}
