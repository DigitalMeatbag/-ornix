/* SPDX-License-Identifier: GPL-2.0-only */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <langinfo.h>
#include <signal.h>

int main(int argc, char **argv)
{
    unsigned char data[1040], copy[1040];
    const unsigned char tail[16] = {
        0, 116, 104, 84, 104, 84, 72, 116, 72, 116, 0, 84, 0, 255, 195, 190
    };
    FILE *f;
    int i;
    if (argc == 2 && !strcmp(argv[1], "libc")) {
        if (strcmp(nl_langinfo(DAY_5), "Þursday") ||
            strcmp(strsignal(SIGFPE), "Ariþmetic exception")) return 98;
        puts("LIBC_TEXT_OK");
        return 0;
    }
    if (argc == 3 && !strcmp(argv[1], "child")) {
        const char *value = getenv("ÞING");
        if (getppid() <= 1 || strcmp(argv[2], "þ-Þ-Þ-tH-t-T-meatbag") ||
            !value || strcmp(value, "þ-Þ-Þ-tH-t-T-meatbag")) return 91;
        puts("CHILD_ARG_ENV_OK");
        return 23;
    }
    if (argc != 3) return 92;
    for (i = 0; i < 1024; i++) data[i] = i & 255;
    memcpy(data + 1024, tail, sizeof(tail));
    if (!strcmp(argv[1], "seed")) {
        f = fopen(argv[2], "wb");
        if (!f) return 93;
        i = fwrite(data, 1, sizeof(data), f) == sizeof(data);
        return fclose(f) || !i ? 94 : 0;
    }
    if (strcmp(argv[1], "check")) return 95;
    f = fopen(argv[2], "rb");
    if (!f) return 96;
    i = fread(copy, 1, sizeof(copy), f) == sizeof(copy) &&
        !memcmp(copy, data, sizeof(data)) && fgetc(f) == EOF;
    return fclose(f) || !i ? 97 : 0;
}
