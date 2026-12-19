/* Private numeric BASE-VER recipe. Emit only after complete validation. */
#include <stdio.h>

int main(int argc, char **argv)
{
    char part[3][32];
    int i, c;
    if (argc != 1) return 2;
    for (i = 0; i < 3; ++i) {
        int n = 0;
        while ((c = getchar()) >= '0' && c <= '9') {
            if (n == 31) return 2;
            part[i][n++] = (char)c;
        }
        if (!n || c != (i == 2 ? '\n' : '.')) return 2;
        part[i][n] = 0;
    }
    if (getchar() != EOF || ferror(stdin)) return 2;
    if (printf("#define BUILDING_GCC_MAJOR %s\n"
               "#define BUILDING_GCC_MINOR %s\n"
               "#define BUILDING_GCC_PATCHLEVEL %s\n"
               "#define BUILDING_GCC_VERSION (BUILDING_GCC_MAJOR * 1000 + BUILDING_GCC_MINOR)\n",
               part[0], part[1], part[2]) < 0) return 1;
    return fflush(stdout) != 0;
}
