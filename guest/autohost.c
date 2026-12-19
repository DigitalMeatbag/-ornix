/* Private config.in substitution for projected object-like definitions. */
#include <stdio.h>
#include <string.h>

static char records[256][256];
static char *values[256];
static int count;

static int line(char *buf)
{
    if (!fgets(buf, 256, stdin)) return ferror(stdin) ? -1 : 0;
    char *end = strchr(buf, '\n');
    if (!end) return -1;
    *end = 0;
    return 1;
}

static const char *lookup(const char *name)
{
    for (int i = count - 1; i >= 0; --i)
        if (!strcmp(records[i], name)) return values[i];
    return NULL;
}

int main(void)
{
    char buf[256];
    int rc, lines = 0;
    for (;;) {
        if (line(buf) != 1) return 2;
        if (!buf[0]) break;
        char *split = strchr(buf, ' ');
        if (!split || split == buf || count == 256) return 2;
        *split++ = 0;
        const char *old = lookup(buf);
        if (old && strcmp(old, split)) return 2;
        memcpy(records[count], buf, (size_t)(split - buf) + strlen(split) + 1);
        values[count] = records[count] + (split - buf);
        ++count;
    }
    if (!count) return 2;
    puts("/* auto-host.h.  Generated from config.in by configure.  */");
    while ((rc = line(buf)) == 1) {
        ++lines;
        char *p = buf;
        if (*p == '#') {
            ++p;
            while (*p == ' ') ++p;
            if (!strncmp(p, "undef ", 6)) {
                const char *name = p + 6;
                const char *value = lookup(name);
                if (value) printf("%.*sdefine %s %s\n", (int)(p - buf), buf, name, value);
                else printf("/* %s */\n", buf);
                continue;
            }
        }
        puts(buf);
    }
    if (rc < 0 || !lines) return 2;
    return ferror(stdout) || fflush(stdout) != 0;
}
