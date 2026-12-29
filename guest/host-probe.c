/* Expand only requested probe names before template substitution. */
#include <stdio.h>
#include <string.h>
#include "probes.h"

int main(void)
{
    char line[256];
    unsigned count = 0;
    int answers = 1;
    while (fgets(line, sizeof line, stdin)) {
        char *end = strchr(line, '\n');
        if (!end) return 2;
        if (answers && line[0] == '\n') answers = 0;
        if (answers && line[0] == '@') {
            *end = 0;
            size_t i;
            for (i = 0; i < sizeof probes / sizeof probes[0]; ++i)
                if (!strcmp(line + 1, probes[i].name)) break;
            if (i == sizeof probes / sizeof probes[0]) return 2;
            if (printf("%s %zu\n", probes[i].name, probes[i].value) < 0) return 2;
            ++count;
        } else if (fputs(line, stdout) < 0) return 2;
    }
    return answers || count != 38 || ferror(stdin) || fflush(stdout) ? 2 : 0;
}
