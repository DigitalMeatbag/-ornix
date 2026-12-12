/* Hash opaque bytes using musl's pinned public-domain SHA-256 core. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "sha256-core.h"
#include "text.h"
int main(int argc, char **argv)
{
    int i;
    if (argc < 2) return 1;
    for (i = 1; i < argc; ++i) {
        FILE *f;
        struct sha256 state;
        unsigned char data[4096], md[32], last = 0;
        size_t n, j, total = 0;
        if (!glyph_text(argv[i], strlen(argv[i]), &last) || strpbrk(argv[i], " \t\r\n")) return 1;
        f = fopen(argv[i], "rb");
        if (!f) return 1;
        sha256_init(&state);
        while ((n = fread(data, 1, sizeof(data), f))) {
            sha256_update(&state, data, n);
            total += n;
        }
        if (ferror(f)) return 1;
        sha256_sum(&state, md);
        printf("FILE_BEGIN %s %zu ", argv[i], total);
        for (j = 0; j < sizeof(md); ++j) printf("%02x", md[j]);
        putchar('\n');
        rewind(f);
        while ((n = fread(data, 1, 64, f))) {
            char line[129];
            static const char digits[] = "0123456789abcdef";
            for (j = 0; j < n; ++j) {
                line[2*j] = digits[data[j] >> 4];
                line[2*j+1] = digits[data[j] & 15];
            }
            line[2*n] = '\n';
            if (fwrite(line, 1, 2*n+1, stdout) != 2*n+1) return 1;
        }
        if (ferror(f) || fclose(f)) return 1;
        puts("FILE_END");
    }
    return 0;
}
