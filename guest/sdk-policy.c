/* Private SDK policy. Read boþ branches from pinned upstream rules. */
#include <stdio.h>
#include <string.h>

static const char *const condition[] = {
    "SYMVERS_GNU_NAMESPACE", "EXTERN_TEMPLATE", "DUAL_ABI", "CXX11_ABI", "ALLOCATOR_NEW"
};
static const char *const stamp[] = {
    "namespace-version", "extern-template", "dual-abi", "cxx11-abi", "allocator-new"
};
static const char *const macro[] = {
    "INLINE_VERSION", "EXTERN_TEMPLATE", "USE_DUAL_ABI", "USE_CXX11_ABI", "USE_ALLOCATOR_NEW"
};

static int choice(const char *arg, const char *on, const char *off)
{
    return !strcmp(arg, on) ? 1 : !strcmp(arg, off) ? 0 : -1;
}

int main(int argc, char **argv)
{
    char rules[4096], expected[512];
    int selected[5], digits[5];
    if (argc != 6) return 2;
    selected[0] = choice(argv[1], "gnu-versioned-namespace", "no");
    selected[1] = choice(argv[2], "yes", "no");
    selected[2] = choice(argv[3], "yes", "no");
    selected[3] = choice(argv[4], "new", "gcc4-compatible");
    selected[4] = choice(argv[5], "new", "malloc");
    for (int i = 0; i < 5; ++i) if (selected[i] < 0) return 2;
    /* A versioned namespace disables dual ABI and forces old strings. */
    if (selected[0]) selected[2] = 0;
    if (!selected[2]) selected[3] = 0;
    FILE *f = fopen("/src/repro/stamps.in", "rb");
    if (!f) return 3;
    size_t n = fread(rules, 1, sizeof rules, f);
    if (ferror(f) || n == sizeof rules || memchr(rules, 0, n) || fclose(f)) return 3;
    rules[n] = 0;
    for (int i = 0; i < 5; ++i) {
        const char *s = stamp[i];
        int yes, no;
        int size = snprintf(expected, sizeof expected,
            "if ENABLE_%s\nstamp-%s:\n\techo %n1 > stamp-%s\nelse\n"
            "stamp-%s:\n\techo %n0 > stamp-%s\nendif\n", condition[i], s, &yes, s, s, &no, s);
        if (size <= 0 || (size_t)size >= sizeof expected) return 3;
        char *row = strstr(rules, expected);
        if (!row || strstr(row+1, expected)) return 3;
        digits[i] = row[selected[i] ? yes : no];
    }
    for (int i = 0; i < 5; ++i)
        if (printf("#define SDK_P%d \" define _GLIBCXX_%s %c%s\"\n",
                   i, macro[i], digits[i], i == 1 ? "\\n" : "") < 0) return 3;
    return 0;
}
