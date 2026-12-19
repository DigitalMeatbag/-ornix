/* Private adapter for pinned BusyBox awk generator programs only. */
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include <string.h>
#include <stdarg.h>
#include <ctype.h>
#include <errno.h>
#include <limits.h>
#include <stdint.h>
#include <time.h>
#include <regex.h>
#include "make-utf8.h"
#include "sha256-core.h"
#include "pins.h"
#define FAST_FUNC
typedef signed char smallint;
typedef unsigned char smalluint;
#define ALIGN2
#define ALIGN4
#define fflush_all() reject()
#define atan2(a,b) (reject(),0.0)
#define sin(a) (reject(),0.0)
#define cos(a) (reject(),0.0)
#define pow(a,b) (reject(),0.0)
#define sqrt(a) (reject(),0.0)
#define exp(a) (reject(),0.0)
#define log(a) (reject(),0.0)
#define ALIGN1
#define ALWAYS_INLINE inline
#define NOINLINE
#define UNUSED_PARAM
#define NORETURN __attribute__((noreturn))
#define MAIN_EXTERNALLY_VISIBLE
#define TRUE 1
#define FALSE 0
#define ARRAY_SIZE(a) (sizeof(a)/sizeof((a)[0]))
#define ENABLE_FEATURE_AWK_GNU_EXTENSIONS 1
#define IF_FEATURE_AWK_GNU_EXTENSIONS(...) __VA_ARGS__
#define ENABLE_FEATURE_ALLOW_EXEC 0
#define ENABLE_FEATURE_AWK_LIBM 0
#define ENABLE_DESKTOP 1
#define SET_PTR_TO_GLOBALS(p) (ptr_to_globals = (struct globals *)(p))
static struct globals *ptr_to_globals;
static int collect_mode;
static char *product;
static size_t product_size;
static FILE *publication;
static void reject(void) NORETURN;
static void reject(void) { fputs("awk rejected\n", stderr); exit(2); }
#define bb_die_memory_exhausted reject
#define bb_error_msg_and_die(...) do { fprintf(stderr, __VA_ARGS__); reject(); } while (0)
static void *required(void *p) { if (!p) reject(); return p; }
#define xzalloc(n) required(calloc(1,n))
#define xstrdup(s) required(strdup(s))
#define xstrndup(s,n) required(strndup(s,n))
#define xrealloc(p,n) required(realloc(p,n))
static char *xasprintf(const char *fmt, ...)
{
    va_list ap;
    char *s;
    va_start(ap, fmt);
    if (vasprintf(&s, fmt, ap) < 0) reject();
    va_end(ap);
    return s;
}
static char *itoa(int n)
{
    static char buf[32];
    snprintf(buf, sizeof buf, "%d", n);
    return buf;
}
#define utoa itoa
static void xregcomp(regex_t *r, const char *s, int flags)
{
    if (regcomp(r, s, flags)) reject();
}
static void validate(const char *p, size_t n)
{
    unsigned char last = 0;
    if (!glyph_text(p, n, &last)) reject();
}
static int name_size(const char *p)
{
    if ((unsigned char)p[0] == 195 && ((unsigned char)p[1] == 158 || (unsigned char)p[1] == 190)) return 2;
    return isalnum((unsigned char)*p) || *p == '_';
}
static const char *endofname(const char *s)
{
    int n;
    while ((n = name_size(s))) s += n;
    return s;
}

/* Compare only inside opt-gaþer. Never replace record bytes. */
static int weight(const unsigned char **s, int *tail)
{
    int c;
    if (*tail) { c = *tail; *tail = 0; return c; }
    c = *(*s)++;
    if (c == 195 && (**s == 190 || **s == 158)) {
        int lower = *(*s)++ == 190;
        *tail = lower ? 104 : 72;
        return lower ? 116 : 84;
    }
    return c;
}
static int order(const char *l, const char *r)
{
    const unsigned char *a = (const unsigned char *)l, *b = (const unsigned char *)r;
    int u = 0, v = 0, x, y;
    if (!collect_mode) return strcmp(l, r);
    do {
        x = weight(&a, &u);
        y = weight(&b, &v);
        if (x != y) return x - y;
    } while (x);
    if (strcmp(l, r)) reject();
    return 0;
}

struct input { const char *name; char *data; size_t size; };
static struct input streams[20];
static int total, cursor;
static void snapshot(const char *name, FILE *f)
{
    struct glyph_utf8_state state = {0};
    size_t n, i, used = 0;
    char buf[8192], *p = NULL;
    validate(name, strlen(name));
    if (!f || total >= 20) reject();
    while ((n = fread(buf, 1, sizeof buf, f))) {
        if (used + n > 1048576) reject();
        for (i = 0; i < n; ++i)
            if (!glyph_utf8_feed(&state, buf[i])) reject();
        p = xrealloc(p, used+n+1);
        memcpy(p+used, buf, n);
        used += n;
    }
    if (ferror(f) || state.need || !used || (f != stdin && fclose(f))) reject();
    struct sha256 state_hash;
    unsigned char md[32];
    char hex[65];
    sha256_init(&state_hash);
    sha256_update(&state_hash, p, used);
    sha256_sum(&state_hash, md);
    for (i = 0; i < 32; ++i) sprintf(hex+2*i, "%02x", md[i]);
    for (i = 0; i < ARRAY_SIZE(pins); ++i)
        if (!strcmp(name, pins[i][0]) && !strcmp(hex, pins[i][1])) break;
    if (i == ARRAY_SIZE(pins)) reject();
    p[used] = 0;
    streams[total++] = (struct input){name,p,used};
}
static struct input *take(const char *name)
{
    if (cursor == total || strcmp(name, streams[cursor].name)) reject();
    return &streams[cursor++];
}
static FILE *xfopen_stdin(const char *name)
{
    struct input *s = take(name);
    return required(fmemopen(s->data, s->size, "r"));
}
static int read_record(FILE *f, void *buf, size_t n)
{
    size_t got = fread(buf, 1, n, f);
    if (ferror(f)) reject();
    return got;
}
static void publish(int status) NORETURN;
static void publish(int status)
{
    if (status || cursor != total || fclose(publication) || !product_size) reject();
    validate(product, product_size);
    if (fwrite(product, 1, product_size, stdout) != product_size || fflush(stdout)) reject();
    exit(0);
}
int awk_main(int, char **);
#include "jobs.h"
int main(int argc, char **argv)
{
    if (argc != 2) reject();
    char **job = select_job(argv[1]);
    int i = 1;
    while (job[i] && (!strcmp(job[i], "-f") || !strcmp(job[i], "-v"))) {
        if (!strcmp(job[i], "-f")) snapshot(job[i+1], fopen(job[i+1], "r"));
        i += 2;
    }
    if (!job[i]) snapshot("-", stdin);
    while (job[i]) {
        snapshot(job[i], fopen(job[i], "r"));
        ++i;
    }
    publication = required(open_memstream(&product, &product_size));
    return awk_main(i, job);
}
