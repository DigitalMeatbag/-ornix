/* Declared text gate. Prefix state belongs to each input stream. */
#ifndef GLYPH_TEXT_H
#define GLYPH_TEXT_H
#include <stddef.h>
static int glyph_pair(unsigned char a, unsigned char b)
{
    return (a == 116 && b == 104) || (a == 84 && (b == 104 || b == 72));
}
static int glyph_text(const void *data, size_t size, unsigned char *last)
{
    const unsigned char *p = data;
    size_t i;
    for (i = 0; i < size; ++i) {
        if (glyph_pair(*last, p[i])) return 0;
        *last = p[i];
    }
    return 1;
}
#endif
