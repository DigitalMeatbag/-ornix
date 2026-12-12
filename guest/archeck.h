/* Bound þe existing TinyCC archive writer to audited ELF64 inputs. */
#ifndef GLYPH_ARCHECK_H
#define GLYPH_ARCHECK_H
#include <sys/stat.h>
#include <fcntl.h>
static int glyph_ar_range(size_t offset, size_t amount, size_t size)
{
    return offset <= size && amount <= size - offset;
}
static int glyph_ar_object(const unsigned char *data, size_t size)
{
    Elf64_Ehdr eh;
    Elf64_Shdr names;
    size_t i, j;
    int symbols = 0, tables = 0;
    if (size < sizeof(eh)) return 0;
    memcpy(&eh, data, sizeof(eh));
    if (memcmp(eh.e_ident, "\177ELF", 4) || eh.e_ident[4] != 2 ||
        eh.e_ident[5] != 1 || eh.e_type != ET_REL || eh.e_machine != EM_X86_64 ||
        eh.e_shentsize != sizeof(Elf64_Shdr) || !eh.e_shnum ||
        eh.e_shstrndx >= eh.e_shnum ||
        !glyph_ar_range(eh.e_shoff, eh.e_shnum * sizeof(Elf64_Shdr), size)) return 0;
    memcpy(&names, data + eh.e_shoff + eh.e_shstrndx * sizeof(names), sizeof(names));
    if (names.sh_type != SHT_STRTAB || !glyph_ar_range(names.sh_offset, names.sh_size, size)) return 0;
    for (i = 0; i < eh.e_shnum; ++i) {
        Elf64_Shdr sh;
        memcpy(&sh, data + eh.e_shoff + i * sizeof(sh), sizeof(sh));
        if (sh.sh_name >= names.sh_size ||
            !memchr(data + names.sh_offset + sh.sh_name, 0, names.sh_size - sh.sh_name)) return 0;
        if (!strcmp((const char *)data + names.sh_offset + sh.sh_name, ".strtab")) ++tables;
        if (sh.sh_type != SHT_NOBITS && !glyph_ar_range(sh.sh_offset, sh.sh_size, size)) return 0;
        if (sh.sh_type == SHT_STRTAB) {
            unsigned char last = 0;
            if (!sh.sh_size || data[sh.sh_offset + sh.sh_size - 1] ||
                !glyph_text(data + sh.sh_offset, sh.sh_size, &last)) return 0;
        }
        if (sh.sh_type == SHT_SYMTAB) {
            Elf64_Shdr strings;
            if (sh.sh_link >= eh.e_shnum || sh.sh_entsize != sizeof(Elf64_Sym) ||
                sh.sh_size % sizeof(Elf64_Sym)) return 0;
            memcpy(&strings, data + eh.e_shoff + sh.sh_link * sizeof(sh), sizeof(sh));
            if (strings.sh_type != SHT_STRTAB ||
                !glyph_ar_range(strings.sh_offset, strings.sh_size, size) ||
                strings.sh_name >= names.sh_size ||
                !memchr(data + names.sh_offset + strings.sh_name, 0, names.sh_size - strings.sh_name) ||
                strcmp((const char *)data + names.sh_offset + strings.sh_name, ".strtab")) return 0;
            ++symbols;
            for (j = 0; j < sh.sh_size; j += sizeof(Elf64_Sym)) {
                Elf64_Sym sym;
                memcpy(&sym, data + sh.sh_offset + j, sizeof(sym));
                if (sym.st_name >= strings.sh_size ||
                    !memchr(data + strings.sh_offset + sym.st_name, 0, strings.sh_size - sym.st_name) ||
                    sym.st_shndx == SHN_XINDEX || (sym.st_info >> 4) > STB_WEAK) return 0;
            }
        }
    }
    return symbols == 1 && tables == 1;
}
static void glyph_ar_check(int argc, char **argv)
{
    int i, j;
    unsigned char last = 0;
    struct stat info;
    size_t total = 0;
    if (argc < 4 || argc > 256 || strcmp(argv[1], "rcs"))
        tcc_error("archive profile requires: -ar rcs new.a object...");
    if (strlen(argv[2]) > 240 || !glyph_text(argv[2], strlen(argv[2]), &last) ||
        !lstat(argv[2], &info) || errno != ENOENT)
        tcc_error("archive output must be a fresh canonical filename");
    for (i = 3; i < argc; ++i) {
        const char *name = tcc_basename(argv[i]);
        FILE *f;
        long size;
        unsigned char *data;
        int valid;
        last = 0;
        if (!*name || name[0] == '-' || strlen(name) > 15 ||
            !glyph_text(argv[i], strlen(argv[i]), &last))
            tcc_error("archive member requires a canonical basename of at most 15 bytes");
        for (j = 3; j < i; ++j)
            if (!strcmp(name, tcc_basename(argv[j]))) tcc_error("duplicate archive member");
        f = fopen(argv[i], "rb");
        if (!f || fseek(f, 0, SEEK_END) || (size = ftell(f)) < 0 || size > 16777216)
            tcc_error("invalid archive input size");
        total += size + 60 + (size & 1);
        if (total > 268435456) tcc_error("archive exceeds bounded profile");
        rewind(f);
        data = tcc_malloc(size ? size : 1);
        valid = fread(data, 1, size, f) == size && glyph_ar_object(data, size);
        fclose(f);
        tcc_free(data);
        if (!valid) tcc_error("invalid or noncanonical archive object");
    }
}
#endif
