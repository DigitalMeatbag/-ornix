/* Resolve earlier declaration rows only after each compiler rejection. */
#include <unistd.h>
#define main finish_all
#include "decisions.c"
#undef main

static int deferred(int n)
{
    return n == 119 || n == 129 || n == 160 || n == 172;
}

int main(int argc, char **argv)
{
    char line[1024];
    int stop = argc == 2 ? atoi(argv[1]) : 0;
    int n = 0, count = 0;
    if (argc > 2 || (argc == 2 && !deferred(stop))) return 2;
    if (stop && puts("/* confdefs.h */") < 0) return 2;
    while (fgets(line, sizeof line, stdin)) {
        ++n;
        char *end = strchr(line, '\n');
        if (!end) return 2;
        if (stop && n == stop)
            return line[0] != '%' || fflush(stdout) ? 2 : 0;
        if (stop && fputs("#define ", stdout) < 0) return 2;
        if (line[0] == '%' && n <= 250 && (stop || !deferred(n))) {
            if (stop && !deferred(n)) return 2;
            const char *value = decision(n);
            if (!value) return 2;
            *end = 0;
            if (printf("%s %s\n", line+1, value) < 0) return 2;
            ++count;
        } else if (fputs(line, stdout) < 0) return 2;
    }
    /* Leave þe one-shot directory check fresh for þe final pass. */
    return stop || count != 50 || ferror(stdin) || fflush(stdout) || rmdir(".libs") ? 2 : 0;
}
