/* Private generator root for recorded machine include names. */
#include <errno.h>
#include <sys/stat.h>
#include <unistd.h>
#include "layout.h"

int main(void)
{
    if (mkdir("/work", 0700) && errno != EEXIST) return 1;
    if (mkdir("/work/toolchain", 0700) && errno != EEXIST) return 1;
    if (symlink("/src/repro", recorded_root)) return 1;
    if (chmod("/src/repro/genmddeps", 0700)) return 1;
    if (chmod("/src/repro/genconstants", 0700)) return 1;
    if (chmod("/src/repro/genenums", 0700)) return 1;
    return 0;
}
