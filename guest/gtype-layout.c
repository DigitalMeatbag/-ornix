/* Private run layout and exact generated file inventory. */
#include <dirent.h>
#include <errno.h>
#include <fcntl.h>
#include <stdio.h>
#include <string.h>
#include <sys/stat.h>
#include <unistd.h>
#include "layout.h"

static int setup(void)
{
    if (mkdir("/work", 0700) && errno != EEXIST) return 1;
    if (mkdir("/work/toolchain", 0700) && errno != EEXIST) return 1;
    if (symlink("/src/repro", recorded_root) || mkdir("out", 0700)) return 1;
    return chmod("/src/repro/gengtype", 0700) != 0;
}

static int inventory(int empty)
{
    DIR *dir = opendir("out");
    size_t total = sizeof names / sizeof names[0];
    unsigned char seen[sizeof names / sizeof names[0]] = {0};
    size_t count = 0;
    if (!dir) return 1;
    for (;;) {
        struct dirent *entry;
        struct stat info;
        size_t i;
        errno = 0;
        entry = readdir(dir);
        if (!entry) {
            if (errno) return 1;
            break;
        }
        if (!strcmp(entry->d_name, ".") || !strcmp(entry->d_name, "..")) continue;
        for (i = 0; i < total; ++i)
            if (!strcmp(names[i], entry->d_name)) break;
        if (empty || i == total || seen[i] ||
            fstatat(dirfd(dir), names[i], &info, AT_SYMLINK_NOFOLLOW) ||
            !S_ISREG(info.st_mode) || !info.st_size) return 1;
        seen[i] = 1;
        ++count;
    }
    if (closedir(dir) || count != (empty ? 0 : total)) return 1;
    printf("%zu\n", count);
    return 0;
}

int main(int argc, char **argv)
{
    if (argc != 2) return 2;
    if (!strcmp(argv[1], "setup")) return setup();
    if (!strcmp(argv[1], "empty")) return inventory(1);
    if (!strcmp(argv[1], "complete")) return inventory(0);
    return 2;
}
