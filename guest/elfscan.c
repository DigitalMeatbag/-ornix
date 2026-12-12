/* Inspect actual ELF symbol/string tables; never transform executable bytes. */
#include <elf.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "text.h"
static unsigned char *data;
static size_t size;
static void fail(const char *message)
{
    fprintf(stderr, "elfscan: %s\n", message);
    exit(1);
}
static void *span(size_t offset, size_t amount)
{
    if (offset > size || amount > size - offset) fail("invalid range");
    return data + offset;
}
int main(int argc, char **argv)
{
    FILE *f;
    Elf64_Ehdr *eh;
    Elf64_Shdr *sh;
    size_t i, j, count = 0, found = 0;
    long extent;
    if (argc < 2 || argc > 3 || !(f = fopen(argv[1], "rb"))) fail("usage: elfscan file [symbol]");
    if (fseek(f, 0, SEEK_END) || (extent = ftell(f)) < 0) fail("cannot size ELF");
    size = extent;
    rewind(f);
    data = malloc(size ? size : 1);
    if (!data || fread(data, 1, size, f) != size) fail("cannot read ELF");
    fclose(f);
    eh = span(0, sizeof(*eh));
    if (memcmp(eh->e_ident, ELFMAG, SELFMAG) || eh->e_ident[EI_CLASS] != ELFCLASS64 ||
        eh->e_ident[EI_DATA] != ELFDATA2LSB || eh->e_machine != EM_X86_64 ||
        eh->e_shentsize != sizeof(*sh)) fail("expected x86-64 ELF");
    sh = span(eh->e_shoff, (size_t)eh->e_shnum * sizeof(*sh));
    for (i = 0; i < eh->e_shnum; ++i) {
        if (sh[i].sh_type == SHT_STRTAB) {
            unsigned char last = 0;
            if (!glyph_text(span(sh[i].sh_offset, sh[i].sh_size), sh[i].sh_size, &last))
                fail("noncanonical ELF string table");
        }
        if (sh[i].sh_type == SHT_SYMTAB || sh[i].sh_type == SHT_DYNSYM) {
            Elf64_Sym *sym = span(sh[i].sh_offset, sh[i].sh_size);
            Elf64_Shdr *strings;
            if (sh[i].sh_link >= eh->e_shnum || sh[i].sh_entsize != sizeof(*sym) ||
                sh[i].sh_size % sizeof(*sym)) fail("invalid symbols");
            strings = &sh[sh[i].sh_link];
            for (j = 1; j < sh[i].sh_size / sizeof(*sym); ++j) {
                const char *name;
                if (sym[j].st_name >= strings->sh_size) fail("invalid symbol name");
                name = span(strings->sh_offset + sym[j].st_name, strings->sh_size - sym[j].st_name);
                if (!memchr(name, 0, strings->sh_size - sym[j].st_name)) fail("unterminated name");
                ++count;
                if (argc == 3 && !strcmp(name, argv[2])) {
                    printf("ELF_SYMBOL %s section=%u\n", name, sym[j].st_shndx);
                    if (sym[j].st_shndx != SHN_UNDEF) ++found;
                }
            }
        }
    }
    if (!count || (argc == 3 && !found)) fail("missing defined symbol");
    printf("ELF_CANONICAL_OK symbols=%zu\n", count);
    free(data);
    return 0;
}
