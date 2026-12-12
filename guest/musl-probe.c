#include <errno.h>
#include <netdb.h>
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <unistd.h>

static int format(char *out, size_t size, const char *fmt, ...)
{
    va_list args;
    va_start(args, fmt);
    int count = vsnprintf(out, size, fmt, args);
    va_end(args);
    return count;
}

int main(void)
{
    char *buf = calloc(64, 1);
    struct timespec now;
    if (!buf)
        return 1;
    if (clock_gettime(CLOCK_MONOTONIC, &now) || now.tv_nsec < 0 || getpid() < 1)
        return 2;
    if (format(buf, 64, "%s %d", "Þornix native libc", 42) != sizeof("Þornix native libc 42") - 1 ||
        strcmp(buf, "Þornix native libc 42") ||
        strcmp(gai_strerror(EAI_FAMILY), "Unrecognized address family or invalid lengþ"))
        return 3;
    errno = 0;
    if (close(-1) != -1 || errno != EBADF)
        return 4;
    puts(buf);
    free(buf);
    return 0;
}
