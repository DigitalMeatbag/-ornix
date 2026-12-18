/* Private generator driver. No caller-selected recipes or file operands. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <sys/stat.h>
#include "make-utf8.h"

#define LIMIT (1024 * 1024)
static unsigned char input[LIMIT + 1];

static int filter(int tree)
{
    static const char prefix[] = "#include \"/src/repro/gcc/";
    struct glyph_utf8_state state = {0};
    size_t used = 0, out = 0, start = 0, i;
    for (;;) {
        size_t n = fread(input + used, 1, 8192 < sizeof input - used ?
                         8192 : sizeof input - used, stdin);
        if (ferror(stdin) || used + n > LIMIT) return 2;
        for (i = used; i < used + n; ++i)
            if (!glyph_utf8_feed(&state, input[i])) return 2;
        used += n;
        if (!n) break;
    }
    if (state.need || !used || input[used-1] != '\n') return 2;
    if (tree) {
        static const char selection[] =
            "#include \"/src/repro/gcc/ada/gcc-interface/ada-tree.def\"\n"
            "#include \"/src/repro/gcc/cp/cp-tree.def\"\n"
            "#include \"/src/repro/gcc/d/d-tree.def\"\n"
            "#include \"/src/repro/gcc/objc/objc-tree.def\"\n";
        if (used != sizeof selection - 1 || memcmp(input, selection, used)) return 2;
    }
    for (i = 0; i < used; ++i) {
        if (input[i] != '\n') continue;
        if (tree) {
            size_t skip = sizeof prefix - 1;
            if (i - start <= skip + 1 || input[i-1] != '"' ||
                memcmp(input + start, prefix, skip)) return 2;
            memmove(input + out, input + start, 10);
            out += 10;
            start += skip;
        }
        if (tree || (i != start && input[start] != '#')) {
            memmove(input + out, input + start, i + 1 - start);
            out += i + 1 - start;
        }
        start = i + 1;
    }
    unsigned char last = 0;
    if (!out || !glyph_text(input, out, &last)) return 2;
    return fwrite(input, 1, out, stdout) == out && !fflush(stdout) ? 0 : 2;
}

int main(int argc, char **argv)
{
    char *args[] = {"/src/repro/make-native", "-rR", "-s", "-f",
                    "/src/repro/Recipe", "all", NULL};
    char *env[] = {"PAÞ=/usr/bin:/bin", "LC_ALL=C", NULL};
    if (argc == 1 && !chmod(args[0], 0700)) execve(args[0], args, env);
    if (argc == 2 && !strcmp(argv[1], "params")) return filter(0);
    if (argc == 2 && !strcmp(argv[1], "tree")) return filter(1);
    return 2;
}
