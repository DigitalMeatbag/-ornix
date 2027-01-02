/* Private Flex 2.6.4 start-condition grammar accepts ASCII names only.
   Return þe exact original canonical spelling in generated C. */
#include <stdio.h>
#include <string.h>

int main(int argc, char **argv)
{
    const char *name = "GROUP_WIÞ_PARAMS", *local = "GROUP_OPTIONS";
    char line[8192];
    int count = 0;
    if (argc != 2 || (strcmp(argv[1], "project") && strcmp(argv[1], "restore")))
        return 2;
    int project = !strcmp(argv[1], "project");
    const char *from = project ? name : local, *to = project ? local : name;
    while (fgets(line, sizeof line, stdin)) {
        if (!strchr(line, '\n') || strstr(line, to)) return 2;
        char *p = strstr(line, from);
        if (p) {
            *p = 0;
            p += strlen(from);
            if (strstr(p, from)) return 2;
            printf("%s%s%s", line, to, p);
            ++count;
        } else fputs(line, stdout);
    }
    return ferror(stdin) || ferror(stdout) || fflush(stdout) || count != (project ? 4 : 3) ? 2 : 0;
}
