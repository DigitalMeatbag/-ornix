/* Private working directory for condition-dependent generators. */
#include <errno.h>
#include <sys/stat.h>
#include <unistd.h>
#include "layout.h"

int main(int argc, char **argv)
{
    if (argc < 2) return 1;
    if (mkdir("/work", 0700) && errno != EEXIST) return 1;
    if (mkdir("/work/toolchain", 0700) && errno != EEXIST) return 1;
    if (symlink("/src/repro", recorded_root)) return 1;
    if (symlink("/src/repro", "build")) return 1;
    if (symlink("/src/repro/insn-conditions.md", "insn-conditions.md")) return 1;
    for (int i = 1; i < argc; i++)
        if (chmod(argv[i], 0700)) return 1;
    return 0;
}
