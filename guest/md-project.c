/* Private generated C text only. A separate token audit must agree. */
#include <stdio.h>

int main(void)
{
    int c, pending = 0;
    while ((c = getchar()) != EOF) {
        if (!c) return 1;
        if (pending) {
            if (c == 'h' || (c == 'H' && pending == 'T')) {
                if (putchar(195) == EOF || putchar(pending == 'T' ? 158 : 190) == EOF)
                    return 1;
                pending = 0;
                continue;
            }
            if (putchar(pending) == EOF) return 1;
            pending = 0;
        }
        if (c == 't' || c == 'T') pending = c;
        else if (putchar(c) == EOF) return 1;
    }
    if (ferror(stdin)) return 1;
    if (pending && putchar(pending) == EOF) return 1;
    return fflush(stdout) != 0;
}
