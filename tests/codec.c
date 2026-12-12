#include <stdio.h>
#include "glyph.h"

int main(void)
{
    unsigned int a, b;
    for (a = 0; a < 256; a++) {
        for (b = 0; b < 256; b++) {
            char block[2] = { a, b };
            u8 pending = 0, out[2];
            unsigned int n;
            glyph_normalize(block, 2);
            fwrite(block, 1, 2, stdout);
            n = glyph_feed(&pending, a, out);
            fwrite(out, 1, n, stdout);
            n = glyph_feed(&pending, b, out);
            fwrite(out, 1, n, stdout);
            if (pending) putchar(pending);
        }
    }
    return ferror(stdout) ? 1 : 0;
}
