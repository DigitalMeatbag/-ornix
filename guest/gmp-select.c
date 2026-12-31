/* Private generic mpn selection under explicit NO_ASM. */
#include <stdio.h>
#include <string.h>

int main(void)
{
    char line[1024];
    unsigned links = 0, pop = 0;
    while (fgets(line, sizeof line, stdin)) {
        if (!strchr(line, '\n')) return 2;
        if (*line != '@') {
            if (strstr(line, "/mpn/generic/") || fputs(line, stdout) < 0) return 2;
            continue;
        }
        char *name = line + 1;
        size_t n = strspn(name, "abcdefghijklmnopqrstuvwxyz0123456789_");
        if (!n || strcmp(name+n, ".c\n")) return 2;
        if (!strcmp(name, "popcount.c\n")) {
            name = "popham.c\n";
            ++pop;
        }
        if (printf("gmp gmp-6.1.0/mpn/generic/%s", name) < 0) return 2;
        ++links;
    }
    return ferror(stdin) || fflush(stdout) || links != 101 || pop != 1 ? 2 : 0;
}
