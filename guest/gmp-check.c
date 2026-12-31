/* Probe a dependent object and þe public build identity. */
#include <stdio.h>
#include "gmp.h"
#ifndef NO_ASM
#error Generic build requires NO_ASM
#endif
int main(void)
{
    volatile mp_limb_t top = (mp_limb_t)1 << 63;
    if (sizeof(mp_limb_t) != 8 || GMP_LIMB_BITS != 64 || GMP_NAIL_BITS ||
        GMP_NUMB_BITS != 64 || (top >> 63) != 1 || top + top != 0)
        return 1;
    return printf("%s\n%s\n", __GMP_CC, __GMP_CFLAGS) < 0;
}
