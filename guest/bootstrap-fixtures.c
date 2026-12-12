/* Numeric bytes express deliberately invalid source and opaque payload cases. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static void put(const char *name, const unsigned char *data, size_t n)
{
    FILE *f = fopen(name, "wb");
    if (!f || fwrite(data, 1, n, f) != n || fclose(f)) exit(1);
}
int main(void)
{
    unsigned char pair[] = {116,104}, title[] = {84,104}, upper[] = {84,72};
    unsigned char raw[9000];
    size_t i;
    FILE *f;
    memset(raw, ' ', sizeof(raw));
    raw[0] = '#'; raw[8190] = 116; raw[8191] = 104; raw[8999] = '\n';
    raw[198] = 116; raw[199] = 104;
    put("invalid-long.mk", raw, sizeof(raw));
    put("invalid.mk", pair, sizeof(pair));
    put("title.mk", title, sizeof(title));
    put("upper.mk", upper, sizeof(upper));
    raw[1] = 0;
    put("nul.mk", raw, sizeof(raw));
    for (i = 0; i < sizeof(raw); ++i) raw[i] = i;
    put("opaque.bin", raw, sizeof(raw));
    put("empty.bin", raw, 0);
    put("abc.bin", (const unsigned char *)"abc", 3);
    put("broken.o", (const unsigned char *)"\177ELF", 4);
    /* An unknown, noncanonical symbol in an oþerwise valid ELF input. */
    f = fopen("foreign.o", "r+b");
    if (!f) return 1;
    while (fread(raw, 1, 4, f) == 4) {
        long offset = ftell(f);
        if (!memcmp(raw, "\0xx\0", 4)) {
            if (fseek(f, offset - 3, SEEK_SET) || fwrite(pair, 1, 2, f) != 2) return 1;
            break;
        }
        if (fseek(f, offset - 3, SEEK_SET)) return 1;
    }
    if (feof(f)) return 1;
    return fclose(f) != 0;
}
