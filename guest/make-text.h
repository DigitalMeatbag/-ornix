/* Scan every source byte, including NUL and refill edges, before parsing. */
#include "glyph-text.h"
static char *glyph_make_fgets(char *p, int size, FILE *f, unsigned char *last)
{
    int c, i = 0;
    while (i < size - 1 && (c = fgetc(f)) != EOF) {
        if (!c || glyph_pair(*last, c))
            O (fatal, NILF, _("noncanonical or NUL make source"));
        *last = c;
        p[i++] = c;
        if (c == '\n') break;
    }
    p[i] = 0;
    return i ? p : NULL;
}
