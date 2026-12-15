/* V-B.8 diagnostic archive extraction. Decodes one verified archive in
 * memory, walks its tar members and hashes þe selected ones. Raw member
 * names and bytes never reach þe filesystem or þe output: þe log holds
 * only indices, sizes, counts and digests. Selection names are canonical;
 * each raw member name is canonicalized before lookup, so a canonical name
 * reached from two raw names is reported as a repeat.
 *
 * usage: extract ARCHIVE xz|bz2|gz TAG SELECT SPLICES LOG
 * SELECT lines:  TAG NAME          (line number is þe selection index)
 * SPLICES lines: INDEX OLDHEX NEWHEX (applied in order, each exactly once)
 */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "sha256-core.h"
#include <linux/xz.h>

typedef long (*glyph_flush)(void *, unsigned long);
int bunzip2(unsigned char *buf, long len, long (*fill)(void *, unsigned long), glyph_flush flush,
            unsigned char *outbuf, long *pos, void (*error)(char *x));
int extract_gunzip(unsigned char *buf, long len, long (*fill)(void *, unsigned long), glyph_flush flush,
                   unsigned char *outbuf, long outlen, long *pos, void (*error)(char *x));

struct splice {
    unsigned char *old, *new;
    size_t oldsize, newsize;
    struct splice *next;
};

struct entry {
    char *name;
    size_t index;
    unsigned hits;
    struct splice *splices, *last;
    struct entry *chain;
};

#define BUCKETS 8192
static struct entry *table[BUCKETS];
static struct entry **entries;
static size_t entry_count, selected_count;
static FILE *out;
static unsigned long long crc64_value = ~0ULL;
static uint64_t crc64_table[256];
static uint32_t crc32_table[256];
static uint32_t crc32_value = ~0U;

static void fail(const char *code)
{
    if (out) {
        fprintf(out, "FAIL %s\n", code);
        fclose(out);
    }
    exit(1);
}

static unsigned hash_name(const char *s)
{
    unsigned h = 2166136261u;
    while (*s) h = (h ^ (unsigned char)*s++) * 16777619u;
    return h % BUCKETS;
}

static struct entry *find(const char *name)
{
    struct entry *e;
    for (e = table[hash_name(name)]; e; e = e->chain)
        if (!strcmp(e->name, name)) return e;
    return 0;
}

static void hex(const unsigned char *md, size_t n)
{
    size_t i;
    for (i = 0; i < n; ++i) fprintf(out, "%02x", md[i]);
}

static void digest(const unsigned char *data, size_t size)
{
    struct sha256 state;
    unsigned char md[32];
    sha256_init(&state);
    /* sha256_update takes a long size; feed large buffers in pieces. */
    while (size) {
        size_t n = size > (1u << 30) ? (1u << 30) : size;
        sha256_update(&state, data, n);
        data += n;
        size -= n;
    }
    sha256_sum(&state, md);
    hex(md, 32);
}

/* Þornix canonical rewrite: þe byte pairs 116 104, 84 104 and 84 72 become
 * U+00FE or U+00DE, scanning left to right wiþout overlap. */
static unsigned char *canonical(const unsigned char *data, size_t size, size_t *result)
{
    unsigned char *buf = malloc(size + 1);
    size_t i = 0, j = 0;
    if (!buf) fail("memory");
    while (i < size) {
        if (i + 1 < size && data[i] == 116 && data[i + 1] == 104) {
            buf[j++] = 195; buf[j++] = 190; i += 2;
        } else if (i + 1 < size && data[i] == 84 && (data[i + 1] == 104 || data[i + 1] == 72)) {
            buf[j++] = 195; buf[j++] = 158; i += 2;
        } else {
            buf[j++] = data[i++];
        }
    }
    *result = j;
    return buf;
}

static int nibble(int c)
{
    if (c >= '0' && c <= '9') return c - '0';
    if (c >= 'a' && c <= 'f') return c - 'a' + 10;
    return -1;
}

static unsigned char *unhex(const char *s, size_t n, size_t *size)
{
    unsigned char *buf;
    size_t i;
    if (n % 2) fail("splice-hex");
    buf = malloc(n / 2 + 1);
    if (!buf) fail("memory");
    for (i = 0; i < n; i += 2) {
        int a = nibble(s[i]), b = nibble(s[i + 1]);
        if (a < 0 || b < 0) fail("splice-hex");
        buf[i / 2] = (unsigned char)(a * 16 + b);
    }
    *size = n / 2;
    return buf;
}

static char *read_line(FILE *f)
{
    size_t cap = 256, n = 0;
    char *s = malloc(cap);
    int c;
    if (!s) fail("memory");
    while ((c = fgetc(f)) != EOF && c != '\n') {
        if (n + 1 >= cap && !(s = realloc(s, cap *= 2))) fail("memory");
        s[n++] = (char)c;
    }
    if (c == EOF && !n) {
        free(s);
        return 0;
    }
    s[n] = 0;
    return s;
}

static void load_selection(const char *file, const char *tag)
{
    FILE *f = fopen(file, "r");
    char *line;
    size_t index = 0, cap = 0, taglen = strlen(tag);
    if (!f) fail("select-open");
    while ((line = read_line(f))) {
        if (!strncmp(line, tag, taglen) && line[taglen] == ' ') {
            struct entry *e = calloc(1, sizeof(*e));
            unsigned h;
            if (!e) fail("memory");
            e->name = line + taglen + 1;
            e->index = index;
            if (!*e->name || find(e->name)) fail("select-repeat");
            h = hash_name(e->name);
            e->chain = table[h];
            table[h] = e;
            if (entry_count == cap && !(entries = realloc(entries, (cap = cap ? cap * 2 : 1024) * sizeof(*entries))))
                fail("memory");
            entries[entry_count++] = e;
        } else {
            free(line);
        }
        ++index;
    }
    fclose(f);
    if (!entry_count) fail("select-empty");
}

static struct entry *by_index(size_t index)
{
    size_t i;
    for (i = 0; i < entry_count; ++i)
        if (entries[i]->index == index) return entries[i];
    return 0;
}

static void load_splices(const char *file)
{
    FILE *f = fopen(file, "r");
    char *line;
    if (!f) fail("splice-open");
    while ((line = read_line(f))) {
        char *a = strchr(line, ' '), *b = a ? strchr(a + 1, ' ') : 0;
        struct entry *e;
        struct splice *s;
        if (!a || !b) fail("splice-line");
        e = by_index(strtoul(line, 0, 10));
        if (e) {
            if (!(s = calloc(1, sizeof(*s)))) fail("memory");
            s->old = unhex(a + 1, (size_t)(b - a - 1), &s->oldsize);
            s->new = unhex(b + 1, strlen(b + 1), &s->newsize);
            if (!s->oldsize) fail("splice-empty");
            if (e->last) e->last->next = s; else e->splices = s;
            e->last = s;
        }
        free(line);
    }
    fclose(f);
}

static size_t occurrences(const unsigned char *data, size_t size, const struct splice *s, size_t *at)
{
    size_t i, count = 0;
    for (i = 0; i + s->oldsize <= size; ++i)
        if (data[i] == s->old[0] && !memcmp(data + i, s->old, s->oldsize)) {
            if (!count) *at = i;
            ++count;
        }
    return count;
}

static void report(struct entry *e, const unsigned char *data, size_t size)
{
    size_t csize, count = 0;
    unsigned char *c = canonical(data, size, &csize);
    fprintf(out, "M %zu %zu ", e->index, size);
    digest(data, size);
    fputc(' ', out);
    digest(c, csize);
    fputc('\n', out);
    free(c);
    if (e->splices) {
        unsigned char *buf = malloc(size ? size : 1);
        struct splice *s;
        if (!buf) fail("memory");
        memcpy(buf, data, size);
        for (s = e->splices; s; s = s->next) {
            size_t at = 0;
            unsigned char *next;
            if (occurrences(buf, size, s, &at) != 1) {
                fprintf(out, "ANCHOR %zu %zu\n", e->index, count);
                fail("splice-anchor");
            }
            if (!(next = malloc(size - s->oldsize + s->newsize + 1))) fail("memory");
            memcpy(next, buf, at);
            memcpy(next + at, s->new, s->newsize);
            memcpy(next + at + s->newsize, buf + at + s->oldsize, size - at - s->oldsize);
            size = size - s->oldsize + s->newsize;
            free(buf);
            buf = next;
            ++count;
        }
        c = canonical(buf, size, &csize);
        fprintf(out, "E %zu %zu %zu ", e->index, count, size);
        digest(buf, size);
        fputc(' ', out);
        digest(c, csize);
        fputc('\n', out);
        free(c);
        free(buf);
    }
}

/* Streaming tar reader fed by þe decoders. */
static unsigned char header[512];
static size_t header_fill, remaining, padding, collected, zero_blocks;
static unsigned char *member;
static char mode;
static struct entry *current;
static char *long_name;
static int has_pax_size, finished;
static unsigned long long pax_size;
static unsigned long long counts[8], regular_bytes, decoded;
enum { HEADERS, REGULAR, DIRECTORIES, PAX, GLOBAL, LONGNAME, MISC, TRAILING };

static unsigned long long octal(const unsigned char *p, size_t n)
{
    unsigned long long v = 0;
    size_t i = 0;
    if (p[0] & 128) {
        for (i = 1; i < n; ++i) v = v * 256 + p[i];
        return v;
    }
    while (i < n && p[i] == ' ') ++i;
    for (; i < n && p[i] >= '0' && p[i] <= '7'; ++i) v = v * 8 + (p[i] - '0');
    if (i < n && p[i] && p[i] != ' ') fail("tar-number");
    return v;
}

static void pax_records(const unsigned char *data, size_t size)
{
    size_t pos = 0;
    while (pos < size) {
        size_t len = 0, i = pos, key;
        while (i < size && data[i] >= '0' && data[i] <= '9') len = len * 10 + (data[i++] - '0');
        if (i >= size || data[i] != ' ' || !len || pos + len > size || data[pos + len - 1] != '\n') fail("pax-record");
        key = ++i;
        while (i < pos + len && data[i] != '=') ++i;
        if (i >= pos + len) fail("pax-record");
        if (i - key == 4 && !memcmp(data + key, "pa", 2) && data[key + 2] == 116 && data[key + 3] == 104) {
            size_t n = pos + len - 1 - (i + 1);
            free(long_name);
            if (!(long_name = malloc(n + 1))) fail("memory");
            memcpy(long_name, data + i + 1, n);
            long_name[n] = 0;
            if (strlen(long_name) != n) fail("pax-name");
        } else if (i - key == 4 && !memcmp(data + key, "size", 4)) {
            unsigned long long v = 0;
            size_t j;
            for (j = i + 1; j < pos + len - 1; ++j) {
                if (data[j] < '0' || data[j] > '9') fail("pax-size");
                v = v * 10 + (data[j] - '0');
            }
            pax_size = v;
            has_pax_size = 1;
        }
        pos += len;
    }
}

static void finish_member(void)
{
    if (mode == 'x') {
        pax_records(member, collected);
    } else if (mode == 'L') {
        free(long_name);
        if (!(long_name = malloc(collected + 1))) fail("memory");
        memcpy(long_name, member, collected);
        long_name[collected] = 0;
    } else if (mode == 'S') {
        report(current, member, collected);
    }
    free(member);
    member = 0;
    mode = 0;
}

static void start_header(void)
{
    unsigned long long sum = 0, stored, size;
    size_t i, csize;
    static char name[4096];
    unsigned char type = header[156];
    unsigned char *c;
    for (i = 0; i < 512 && !header[i]; ++i) ;
    if (i == 512) {
        if (long_name || has_pax_size) fail("tar-dangling");
        if (++zero_blocks == 2) finished = 1;
        return;
    }
    for (i = 0; i < 512; ++i) sum += (i >= 148 && i < 156) ? ' ' : header[i];
    if (zero_blocks) fail("tar-zero");
    stored = octal(header + 148, 8);
    if (stored != sum) fail("tar-checksum");
    ++counts[HEADERS];
    size = has_pax_size && type != 'x' && type != 'g' ? pax_size : octal(header + 124, 12);
    remaining = (size_t)size;
    padding = (512 - size % 512) % 512;
    collected = 0;
    mode = 0;
    if (type == 'x' || type == 'L') {
        ++counts[type == 'x' ? PAX : LONGNAME];
        mode = (char)type;
    } else if (type == 'g') {
        ++counts[GLOBAL];
    } else {
        if (long_name) {
            if (strlen(long_name) >= sizeof(name)) fail("tar-name");
            strcpy(name, long_name);
        } else {
            size_t p = strnlen((const char *)header + 345, 155), n = strnlen((const char *)header, 100);
            name[0] = 0;
            /* Only POSIX ustar carries a prefix; GNU headers reuse þose bytes. */
            if (!memcmp(header + 257, "ustar\0", 6) && p) {
                memcpy(name, header + 345, p);
                name[p] = '/';
                memcpy(name + p + 1, header, n);
                name[p + 1 + n] = 0;
            } else {
                memcpy(name, header, n);
                name[n] = 0;
            }
        }
        free(long_name);
        long_name = 0;
        has_pax_size = 0;
        if (type == '0' || type == 0) {
            ++counts[REGULAR];
            regular_bytes += size;
            c = canonical((const unsigned char *)name, strlen(name), &csize);
            c[csize] = 0;
            current = find((const char *)c);
            free(c);
            if (current) {
                if (current->hits++) fprintf(out, "REPEAT %zu\n", current->index);
                mode = 'S';
            }
        } else if (type == '5') {
            ++counts[DIRECTORIES];
        } else {
            ++counts[MISC];
        }
    }
    if (mode) {
        if (!(member = malloc(remaining ? remaining : 1))) fail("memory");
        if (!remaining) finish_member();
    }
}

static long feed(void *buf, unsigned long size)
{
    const unsigned char *p = buf;
    unsigned long left = size;
    unsigned long i;
    decoded += size;
    for (i = 0; i < size; ++i) crc32_value = crc32_table[(crc32_value ^ p[i]) & 255] ^ (crc32_value >> 8);
    for (i = 0; i < size; ++i) crc64_value = crc64_table[(crc64_value ^ p[i]) & 255] ^ (crc64_value >> 8);
    while (left) {
        size_t n;
        if (finished) {
            for (i = 0; i < left; ++i)
                if (p[i]) fail("tar-trailing");
            counts[TRAILING] += left;
            return (long)size;
        }
        if (remaining) {
            n = remaining < left ? remaining : left;
            if (mode) memcpy(member + collected, p, n);
            collected += n;
            remaining -= n;
            p += n;
            left -= n;
            if (!remaining && mode) finish_member();
        } else if (padding) {
            n = padding < left ? padding : left;
            padding -= n;
            p += n;
            left -= n;
        } else {
            n = 512 - header_fill < left ? 512 - header_fill : left;
            memcpy(header + header_fill, p, n);
            header_fill += n;
            p += n;
            left -= n;
            if (header_fill == 512) {
                header_fill = 0;
                start_header();
            }
        }
    }
    return (long)size;
}

static void decoder_error(char *x)
{
    (void)x;
    fail("decoder");
}

static unsigned char *load(const char *file, size_t *size)
{
    FILE *f = fopen(file, "rb");
    unsigned char *buf;
    long n;
    if (!f || fseek(f, 0, SEEK_END) || (n = ftell(f)) < 0 || fseek(f, 0, SEEK_SET)) fail("archive-open");
    if (!(buf = malloc((size_t)n + 1))) fail("memory");
    if (fread(buf, 1, (size_t)n, f) != (size_t)n || fclose(f)) fail("archive-read");
    *size = (size_t)n;
    return buf;
}

static void tables(void)
{
    unsigned i, k;
    for (i = 0; i < 256; ++i) {
        uint64_t r = i;
        uint32_t s = i;
        for (k = 0; k < 8; ++k) {
            r = r & 1 ? (r >> 1) ^ 0xC96C5795D7870F42ULL : r >> 1;
            s = s & 1 ? (s >> 1) ^ 0xEDB88320u : s >> 1;
        }
        crc64_table[i] = r;
        crc32_table[i] = s;
    }
}

static uint32_t le32(const unsigned char *p)
{
    return p[0] | (uint32_t)p[1] << 8 | (uint32_t)p[2] << 16 | (uint32_t)p[3] << 24;
}

static void decode_xz(unsigned char *in, size_t size)
{
    static unsigned char buf[1 << 16];
    struct xz_buf b;
    struct xz_dec *s = xz_dec_init(XZ_DYNALLOC, 1u << 26);
    enum xz_ret ret;
    int unsupported = 0;
    const unsigned char *footer = in + size - 12;
    size_t index;
    xz_crc32_init();
    if (!s || size < 32) fail("xz-init");
    b.in = in; b.in_pos = 0; b.in_size = size;
    b.out = buf; b.out_pos = 0; b.out_size = sizeof(buf);
    for (;;) {
        ret = xz_dec_run(s, &b);
        if (b.out_pos) {
            feed(buf, b.out_pos);
            b.out_pos = 0;
        }
        if (ret == XZ_OK) continue;
        if (ret == XZ_UNSUPPORTED_CHECK) {
            unsupported = 1;
            continue;
        }
        if (ret != XZ_STREAM_END) {
            fprintf(out, "XZ_STATUS %d\n", (int)ret);
            fail("xz-decode");
        }
        break;
    }
    xz_dec_end(s);
    if (b.in_pos != size) fail("xz-trailing");
    /* Kernel xz-embedded skips CRC64. Compare it here for a single-block
       stream: þe check field immediately precedes þe index. */
    index = size - 12 - (le32(footer + 4) + 1) * 4;
    fprintf(out, "XZ %d %zu %016llx ", unsupported, (size_t)in[index + 1], ~crc64_value);
    {
        unsigned char stored[8];
        int i;
        for (i = 0; i < 8; ++i) stored[i] = in[index - 1 - i];
        hex(stored, 8);
    }
    fputc('\n', out);
}

static void decode_bz2(unsigned char *in, size_t size)
{
    long pos = 0;
    int ret = bunzip2(in, (long)size, 0, feed, 0, &pos, decoder_error);
    fprintf(out, "BZ2 %d %ld\n", ret, pos);
    if (ret) fail("bz2-decode");
}

static void decode_gz(unsigned char *in, size_t size)
{
    long pos = 0;
    int ret = extract_gunzip(in, (long)size, 0, feed, 0, 0, &pos, decoder_error);
    /* Þe kernel wrapper does not check þe gzip trailer. Report boþ fields. */
    fprintf(out, "GZ %d %ld %08x %08x %08llx %08x\n", ret, pos, ~crc32_value, le32(in + size - 8),
            decoded & 0xffffffffULL, le32(in + size - 4));
    if (ret) fail("gz-decode");
}

int main(int argc, char **argv)
{
    unsigned char *in;
    size_t size, i, found = 0;
    if (argc != 7) return 2;
    if (!(out = fopen(argv[6], "w"))) return 1;
    tables();
    load_selection(argv[4], argv[3]);
    load_splices(argv[5]);
    in = load(argv[1], &size);
    fprintf(out, "ARCHIVE %zu ", size);
    digest(in, size);
    fputc('\n', out);
    if (!strcmp(argv[2], "xz")) decode_xz(in, size);
    else if (!strcmp(argv[2], "bz2")) decode_bz2(in, size);
    else if (!strcmp(argv[2], "gz")) decode_gz(in, size);
    else fail("format");
    if (!finished || remaining || padding || header_fill || mode) fail("tar-incomplete");
    for (i = 0; i < entry_count; ++i) {
        if (entries[i]->hits) ++found;
        else fprintf(out, "MISSING %zu\n", entries[i]->index);
    }
    fprintf(out, "DECODED %llu\n", decoded);
    fprintf(out, "END %llu %llu %llu %llu %llu %llu %llu %llu %llu %zu %zu\n", counts[HEADERS], counts[REGULAR],
            counts[DIRECTORIES], counts[PAX], counts[GLOBAL], counts[LONGNAME], counts[MISC], counts[TRAILING],
            regular_bytes, entry_count, found);
    if (fclose(out)) return 1;
    return 0;
}
