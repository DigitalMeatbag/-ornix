/* Uppercase complete generator names in þe ASCII and glyph profile. */
#ifndef GLYPH_TOOLCHAIN_CASE_H
#define GLYPH_TOOLCHAIN_CASE_H
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static __attribute__((unused)) void glyph_upper_name(char *name)
{
  unsigned char *p = (unsigned char *) name;
  while (*p) {
    if (*p == 195) {
      if (p[1] != 158 && p[1] != 190) abort();
      p[1] = 158; p += 2;
    } else if ((*p == 't' || *p == 'T') && (p[1] == 'h' || p[1] == 'H')) {
      p[0] = 195; p[1] = 158; p += 2;
    } else {
      if (*p >= 128) abort();
      if (*p >= 'a' && *p <= 'z') *p -= 'a' - 'A';
      ++p;
    }
  }
}
static __attribute__((unused)) void glyph_upper_span(FILE *out, const char *name, size_t size)
{
  size_t i = 0;
  if (memchr(name, 0, size)) abort();
  while (i < size) {
    unsigned int c = (unsigned char) name[i];
    if (c == 195) {
      if (i + 1 >= size || ((unsigned char) name[i + 1] != 158
          && (unsigned char) name[i + 1] != 190)) abort();
      fputc(195, out); fputc(158, out); i += 2;
    } else if ((c == 't' || c == 'T') && i + 1 < size
               && (name[i + 1] == 'h' || name[i + 1] == 'H')) {
      fputc(195, out); fputc(158, out); i += 2;
    } else {
      if (c >= 128) abort();
      fputc(c >= 'a' && c <= 'z' ? c - ('a' - 'A') : c, out);
      ++i;
    }
  }
}
#endif
