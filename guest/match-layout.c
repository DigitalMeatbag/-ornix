/* Private layout for pattern generation. */
#include <errno.h>
#include <sys/stat.h>
#include <unistd.h>
#include "layout.h"

int main(void)
{
    if (mkdir("/work", 0700) && errno != EEXIST) return 1;
    if (mkdir("/work/toolchain", 0700) && errno != EEXIST) return 1;
    if (symlink("/src/repro", recorded_root)) return 1;
    if (symlink("/src/repro", "build")) return 1;
    if (symlink("/src/repro/cfn-operators.pd", "cfn-operators.pd")) return 1;
    return chmod("/src/repro/genmatch", 0700) != 0;
}
