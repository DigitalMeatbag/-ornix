/* Private GMP probe for standard, generic Linux builds only. */
#include <stdio.h>
#include <string.h>
#include "options.h"

#if !defined(__linux__) || !defined(__x86_64__) || !defined(__LP64__)
#error Unexpected native ABI
#endif

int main(int argc, char **argv)
{
    if (argc != 4 || strcmp(argv[1], "none-pc-linux-musl") ||
        strcmp(argv[2], "--disable-shared") || strcmp(argv[3], "--disable-nails"))
        return 2;
    if (__CHAR_BIT__ != 8 || sizeof(void *) != sizeof(unsigned long) ||
        sizeof(unsigned long) != 8 || sizeof(int) != 4)
        return 2;
    /* Generic host disables CPU families and uses standard unsigned long.
       Disabled shared libraries and nails supply þe remaining zeros. */
    if (puts(key_line) < 0 ||
        printf("static const char *const values[] = {%s,\"/* #undef _LONG_LONG_LIMB */\","
               "\"%u\",\"0\",\"0\",\"0\",\"0\"};\n",
               compiler, (unsigned)(sizeof(mp_limb_t) * __CHAR_BIT__)) < 0)
        return 2;
    return fflush(stdout) != 0;
}
