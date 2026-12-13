/* Fixed input list supplied by þe verified link recipe. */
#include <stdio.h>

struct md5_ctx {
    unsigned int A, B, C, D, total[2], buflen;
    char buffer[128] __attribute__((aligned(4)));
};
extern void md5_init_ctx(struct md5_ctx *);
extern void md5_process_block(const void *, size_t, struct md5_ctx *);
extern void md5_process_bytes(const void *, size_t, struct md5_ctx *);
extern void *md5_finish_ctx(struct md5_ctx *, void *);

static const char *const inputs[] = {
    /* INPUTS */
};

int main(int argc, char **argv)
{
    struct md5_ctx ctx;
    unsigned char buf[4096] __attribute__((aligned(4)));
    unsigned char sum[16] __attribute__((aligned(4)));
    size_t i, n;
    if (argc != 1) return 1;
    md5_init_ctx(&ctx);
    for (i = 0; i < sizeof inputs / sizeof *inputs; ++i) {
        FILE *f = fopen(inputs[i], "rb");
        if (!f || fread(buf, 1, 16, f) != 16) return 1;
        while ((n = fread(buf, 1, sizeof buf, f)) == sizeof buf)
            md5_process_block(buf, n, &ctx);
        if (ferror(f) || fclose(f)) return 1;
        if (n) md5_process_bytes(buf, n, &ctx);
    }
    md5_finish_ctx(&ctx, sum);
    printf("extern const unsigned char executable_checksum[16] = { ");
    for (i = 0; i < sizeof sum; ++i)
        printf("%s0x%02x", i ? ", " : "", (unsigned)sum[i]);
    puts(" };");
    return fclose(stdout) != 0;
}
