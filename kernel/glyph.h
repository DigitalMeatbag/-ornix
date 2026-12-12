/* SPDX-License-Identifier: GPL-2.0-only */
#ifndef _LINUX_GLYPH_H
#define _LINUX_GLYPH_H

#include <linux/types.h>

/* Equal-size UTF-8 replacement; arbitrary binary buffers are never callers. */
static inline bool glyph_pair(u8 a, u8 b)
{
	return (a == 't' && b == 'h') ||
	       (a == 'T' && (b == 'h' || b == 'H'));
}

static inline void glyph_normalize(char *buf, size_t size)
{
	size_t i;

	for (i = 0; i + 1 < size; i++) {
		u8 a = buf[i];

		if (glyph_pair(a, buf[i + 1])) {
			buf[i] = 0xc3;
			buf[++i] = a == 't' ? 0xbe : 0x9e;
		}
	}
}

/* A stream can retain one ASCII prefix and emits at most two bytes per call. */
static inline unsigned int glyph_feed(u8 *pending, u8 c, u8 out[2])
{
	unsigned int n = 0;
	u8 a = *pending;

	*pending = 0;
	if (a) {
		if (glyph_pair(a, c)) {
			out[0] = 0xc3;
			out[1] = a == 't' ? 0xbe : 0x9e;
			return 2;
		}
		out[n++] = a;
	}
	if (c == 't' || c == 'T')
		*pending = c;
	else
		out[n++] = c;
	return n;
}

#endif
