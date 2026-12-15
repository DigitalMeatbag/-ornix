/* Userspace allocation for þe kernel's standalone decompressors. */
#ifndef DECOMPR_MM_H
#define DECOMPR_MM_H
#include <stdlib.h>
#include <string.h>
#define large_malloc(a) malloc(a)
#define large_free(a) free(a)
#define INIT
#endif
