/* Private execution checks. Only fill named rows after all checks pass. */
#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <sys/wait.h>
#include <unistd.h>

static int mapped(int fd, int flags, size_t n)
{
    unsigned char *p = mmap(NULL, n, PROT_READ | PROT_WRITE, MAP_PRIVATE | flags, fd, 0);
    if (p == MAP_FAILED) return 0;
    int ok = 1;
    for (size_t i = 0; i < n; ++i)
        if (p[i]) ok = 0;
    volatile unsigned char *v = p;
    v[0] = 33;
    v[n-1] = 44;
    return v[0] == 33 && v[n-1] == 44 && !munmap(p, n) && ok;
}

static int mappings(void)
{
    long n = sysconf(_SC_PAGESIZE);
    if (n < 2 || !mapped(-1, MAP_ANONYMOUS, n)) return 0;
    int fd = open("/dev/zero", O_RDWR);
    if (fd < 0 || !mapped(fd, 0, n) || close(fd)) return 0;
    fd = open("/src/repro/unknown", O_RDONLY);
    if (fd < 0) return 0;
    const char *p = mmap(NULL, 10, PROT_READ, MAP_PRIVATE, fd, 0);
    return p != MAP_FAILED && !memcmp(p, "@UNKNOWN\n\n", 10) && !munmap((void *)p, 10) && !close(fd);
}

static int waited(pid_t pid, int code)
{
    int status;
    return pid > 0 && waitpid(pid, &status, 0) == pid &&
           WIFEXITED(status) && WEXITSTATUS(status) == code;
}

static int children(void)
{
    pid_t parent = getpid();
    pid_t pid = fork();
    if (!pid) _exit(31);
    if (!waited(pid, 31)) return 0;
    pid = vfork();
    if (!pid) _exit(32);
    return waited(pid, 32) && getpid() == parent;
}

int main(void)
{
    static const char *const names[] = {
        "HAVE_WORKING_MBSTOWCS", "HAVE_MMAP_FILE", "HAVE_MMAP_DEV_ZERO",
        "HAVE_MMAP_ANON", "HAVE_WORKING_VFORK", "HAVE_WORKING_FORK"
    };
    wchar_t text[2];
    if (mbstowcs(NULL, "", 0) != 0 || mbstowcs(text, "A", 2) != 1 ||
        text[0] != L'A' || text[1] != 0) return 3;
    if (!mappings()) return 4;
    if (!children()) return 5;
    char line[256];
    unsigned i = 0;
    int active = 1;
    while (fgets(line, sizeof line, stdin)) {
        char *end = strchr(line, '\n');
        if (!end) return 2;
        if (line[0] == '\n') active = 0;
        if (active && line[0] == '!') {
            *end = 0;
            if (i >= 6 || strcmp(line + 1, names[i])) return 2;
            if (printf("%s 1\n", names[i++]) < 0) return 2;
        } else if (fputs(line, stdout) < 0) return 2;
    }
    return active || i != 6 || ferror(stdin) || fflush(stdout) ? 2 : 0;
}
