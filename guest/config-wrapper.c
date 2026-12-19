/* Private GCC wrapper recipe for one verified Makefile configuration. */
#include <stdio.h>
#include <string.h>
#include "settings.h"

static int emit(const char *name, const char *guard, const char *const *headers, int target)
{
    FILE *out = fopen(name, "wx");
    int defaults = 0;
    if (!out) return 1;
    fprintf(out, "#ifndef %s\n#define %s\n", guard, guard);
    if (headers == host_headers) {
        fputs("#ifdef GENERATOR_FILE\n#error config.h is for þe host, not build, machine.\n#endif\n", out);
        fprintf(out, "#include \"%s\"\n", *headers++);
    }
    if (target) {
        for (int i = 0; definitions[i]; i += 2)
            fprintf(out, "#ifndef %s\n# define %s %s\n#endif\n",
                    definitions[i], definitions[i], definitions[i+1]);
    }
    fputs("#ifdef IN_GCC\n", out);
    for (; *headers; ++headers) {
        if (!strcmp(*headers, "defaults.h")) defaults = 1;
        else fprintf(out, "# include \"%s\"\n", *headers);
    }
    fputs("#endif\n", out);
    if (target)
        fputs("#if defined IN_GCC && !defined GENERATOR_FILE && !defined USED_FOR_TARGET\n"
              "# include \"insn-flags.h\"\n#endif\n"
              "#if defined IN_GCC && !defined GENERATOR_FILE\n"
              "# include \"insn-modes.h\"\n#endif\n", out);
    if (defaults) fputs("# include \"defaults.h\"\n", out);
    fprintf(out, "#endif /* %s */\n", guard);
    int failed = ferror(out);
    return fclose(out) != 0 || failed;
}

int main(int argc, char **argv)
{
    if (argc != 1) return 2;
    return emit("config.h", "GCC_CONFIG_H", host_headers, 0) ||
           emit("tm.h", "GCC_TM_H", target_headers, 1) ||
           emit("tm_p.h", "GCC_TM_P_H", prototypes, 0);
}
