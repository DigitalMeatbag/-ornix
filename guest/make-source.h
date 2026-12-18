/* Snapshot and validate an entire source stream before any parse effect. */
#include "glyph-text.h"
static FILE *glyph_make_source(FILE *input)
{
    FILE *copy = tmpfile();
    struct glyph_utf8_state state = {0, 0, 0, 0};
    unsigned char data[8192];
    size_t n, i;
    if (!copy) O (fatal, NILF, _("make source snapshot failed"));
    while ((n = fread(data, 1, sizeof(data), input))) {
        for (i = 0; i < n; ++i)
            if (!glyph_utf8_feed(&state, data[i]))
                O (fatal, NILF, _("invalid canonical UTF-8 make source"));
        if (fwrite(data, 1, n, copy) != n)
            O (fatal, NILF, _("make source snapshot failed"));
    }
    if (ferror(input) || state.need)
        O (fatal, NILF, _("invalid canonical UTF-8 make source"));
    if (fclose(input) || fflush(copy) || fseek(copy, 0, SEEK_SET))
        O (fatal, NILF, _("make source snapshot failed"));
    return copy;
}
static char *glyph_make_fgets(char *p, int size, FILE *f, unsigned char *last)
{
    (void)last;
    return fgets(p, size, f);
}
