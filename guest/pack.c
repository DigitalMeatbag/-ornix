/* Private serial transport. Literal runs and non-overlapping backward copies. */
#include <stdio.h>
#include <string.h>
#include "sha256-core.h"
#include "text.h"

static unsigned char block[65536];
static unsigned int slots[65536];
static char line[129];
static unsigned used;

static int emit(int value)
{
    static const char hex[] = "0123456789abcdef";
    line[used++] = hex[(value >> 4) & 15];
    line[used++] = hex[value & 15];
    if (used == 128) {
        line[128] = '\n';
        used = 0;
        return fwrite(line, 1, 129, stdout) == 129;
    }
    return 1;
}

static int literal(unsigned pos, unsigned n)
{
    if (n && !emit(n-1)) return 0;
    while (n--) if (!emit(block[pos++])) return 0;
    return 1;
}

static int pack(unsigned n)
{
    unsigned i = 0, start = 0;
    memset(slots, 0, sizeof slots);
    while (i < n) {
        unsigned len = 0, dist = 0;
        if (i+4 <= n) {
            unsigned key;
            memcpy(&key, block+i, 4);
            unsigned slot = (key * 2654435761u) >> 16;
            unsigned prev = slots[slot];
            slots[slot] = i+1;
            if (prev) {
                dist = i+1-prev;
                while (len < 131 && len < dist && i+len < n &&
                       block[i+len] == block[i+len-dist]) ++len;
            }
        }
        if (len >= 4) {
            if (!literal(start, i-start) || !emit(128+len-4) ||
                !emit(dist >> 8) || !emit(dist)) return 0;
            i += len;
            start = i;
        } else if (++i-start == 128) {
            if (!literal(start, 128)) return 0;
            start = i;
        }
    }
    return literal(start, i-start);
}

int main(int argc, char **argv)
{
    if (argc < 2) return 1;
    for (int i = 1; i < argc; ++i) {
        unsigned char md[32], last = 0;
        struct sha256 state;
        size_t size = 0, n;
        if (!glyph_text(argv[i], strlen(argv[i]), &last) || strpbrk(argv[i], " \t\r\n")) return 1;
        FILE *f = fopen(argv[i], "rb");
        if (!f) return 1;
        sha256_init(&state);
        while ((n = fread(block, 1, sizeof block, f))) {
            size += n;
            if (size > 41943040) return 1;
            sha256_update(&state, block, n);
        }
        if (ferror(f) || fseek(f, 0, SEEK_SET)) return 1;
        sha256_sum(&state, md);
        printf("FILE_PACK %s %zu ", argv[i], size);
        for (int j = 0; j < 32; ++j) printf("%02x", md[j]);
        putchar('\n');
        while ((n = fread(block, 1, sizeof block, f))) if (!pack(n)) return 1;
        if (ferror(f) || fclose(f)) return 1;
        if (used) {
            line[used++] = '\n';
            if (fwrite(line, 1, used, stdout) != used) return 1;
            used = 0;
        }
        puts("FILE_END");
    }
    return fflush(stdout) != 0;
}
