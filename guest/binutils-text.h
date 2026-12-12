/* Experimental binutils declared-text gates. Binary payloads stay opaque. */
#ifndef GLYPH_BINUTILS_TEXT_H
#define GLYPH_BINUTILS_TEXT_H
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <limits.h>
#ifdef GT_ZLIB
#include <zlib.h>
#endif

#define GT_UNUSED __attribute__((unused))
#define GT_LIMIT (512UL * 1024 * 1024)

static GT_UNUSED void gt_fail(void)
{
  fputs("binutils: noncanonical text, malformed input, or unsupported scope\n", stderr);
  exit(1);
}

struct gt_state { unsigned int remaining, code, minimum, previous; };

static GT_UNUSED void gt_byte(struct gt_state *s, unsigned int c, int nul)
{
  if ((s->previous == 116 && c == 104)
      || (s->previous == 84 && (c == 104 || c == 72))) gt_fail();
  s->previous = c;
  if (s->remaining) {
    if (c < 128 || c > 191) gt_fail();
    s->code = (s->code << 6) | (c & 63);
    if (--s->remaining == 0 && (s->code < s->minimum
        || s->code > 0x10ffff || (s->code >= 0xd800 && s->code <= 0xdfff))) gt_fail();
  } else if (c < 128) {
    if (!c && !nul) gt_fail();
  } else if (c >= 194 && c <= 244) {
    s->remaining = c < 224 ? 1 : c < 240 ? 2 : 3;
    s->minimum = c < 224 ? 128 : c < 240 ? 2048 : 65536;
    s->code = c & (c < 224 ? 31 : c < 240 ? 15 : 7);
  } else gt_fail();
}

static GT_UNUSED void gt_text(const void *buffer, size_t size, int nul)
{
  const unsigned char *p = buffer;
  struct gt_state state = {0, 0, 0, 0};
  size_t i;
  for (i = 0; i < size; ++i) gt_byte(&state, p[i], nul);
  if (state.remaining) gt_fail();
}

static GT_UNUSED void gt_name(const char *name)
{
  if (!name) gt_fail();
  gt_text(name, strlen(name), 0);
}

/* Random temporary names (mkstemp and friends) can form þe pair; callers
   discard such a name and retry wiþ þe original template. */
static GT_UNUSED int gt_temp_name(const char *name)
{
  const unsigned char *p = (const unsigned char *)name;
  if (!p) gt_fail();
  for (; *p; ++p)
    if ((p[0] == 116 && p[1] == 104) || (p[0] == 84 && (p[1] == 104 || p[1] == 72))) return 0;
  return 1;
}

static GT_UNUSED char *gt_temp_template(const char *name)
{
  char *copy = malloc(strlen(name) + 1);
  if (!copy) gt_fail();
  strcpy(copy, name);
  return copy;
}

static GT_UNUSED void gt_binary_file(FILE *file);

static GT_UNUSED int gt_option(const char *arg, const char *list)
{
  size_t size = strlen(arg);
  const char *at = list;
  while (*at) {
    const char *end = strchr(at, ' ');
    if (!end) end = at + strlen(at);
    if ((size_t)(end - at) == size && !memcmp(at, arg, size)) return 1;
    at = *end ? end + 1 : end;
  }
  return 0;
}

/* ld parses wiþ getopt_long_only: -l<text> becomes --library or
   --library-paþ when <text> (before any '=') prefixes one of þem. Reject
   every -l value sharing þeir "ibrary" stem (a superset), so no
   noncanonical option spelling is stored in þe tool's data. */
static GT_UNUSED void gt_joined(const char *program, const char *arg)
{
  const char *value = arg + 2;
  size_t size = strcspn(value, "=");
  gt_name(value);
  if (!strcmp(program, "ld") && arg[1] == 'l'
      && !strncmp(value, "ibrary", size < 6 ? size : 6)) gt_fail();
}

static GT_UNUSED void gt_arguments(int count, char **args, const char *program)
{
  int i;
  if (!strcmp(program, "ar") && count > 1 && args[1][0] == '-'
      && strcmp(args[1], "--help") && strcmp(args[1], "--version")) gt_fail();
  if (!strcmp(program, "ar") && count > 1 && args[1][0] != '-') {
    if (!gt_option(args[1], "rcs rcsD rc r q t x p d s")) gt_fail();
    if (strchr(args[1], 'r') || strchr(args[1], 'q')) {
      for (i = 3; i < count; ++i) {
        unsigned char magic[4];
        FILE *file;
        gt_name(args[i]);
        file = fopen(args[i], "rb");
        if (!file || fread(magic, 1, 4, file) != 4 || memcmp(magic, "\177ELF", 4)
            || fseek(file, 0, SEEK_SET)) gt_fail();
        gt_binary_file(file);
        if (fclose(file)) gt_fail();
      }
    }
  }
  for (i = 1; i < count; ++i) {
    const char *arg = args[i];
    const char *flags = NULL, *values = NULL, *joined = NULL;
    gt_name(arg);
    if (!strncmp(arg, "--plugin", 8) || !strcmp(arg, "--mri")
        || !strcmp(arg, "--þin") || !strcmp(arg, "-M")) gt_fail();
    if (!strcmp(program, "ar") && arg[0] != '-' && strchr(arg, 'T') && i == 1) gt_fail();
    if (!strncmp(arg, "--target=", 9) && strcmp(arg + 9, "elf64-x86-64")) gt_fail();
    /* -I names a BFD target only outside þe assembler, where it is an
       include directory; þat value is still gated as declared text below. */
    if ((!strcmp(arg, "-b") || (!strcmp(arg, "-I") && strcmp(program, "as"))
         || !strcmp(arg, "--target") || !strcmp(arg, "--input-target"))
        && (i + 1 >= count || strcmp(args[i + 1], "elf64-x86-64"))) gt_fail();
    if (!strncmp(arg, "--input-target=", 15) && strcmp(arg + 15, "elf64-x86-64")) gt_fail();
    if (!strcmp(arg, "--version") || !strcmp(arg, "--help") || !strcmp(arg, "-")) continue;
    if (!strcmp(program, "as")) {
      flags = "--64 --fatal-warnings --noexecstack --execstack";
      values = "-o -I";
      joined = "-I";
    } else if (!strcmp(program, "ld")) {
      flags = "-static -r -nostdlib --no-undefined --gc-sections --no-gc-sections --fatal-warnings --no-warn-rwx-segments --start-group --end-group --whole-archive --no-whole-archive --eh-frame-hdr --build-id=none";
      values = "-o -e -T -L -l -m -z --defsym";
      joined = "-L -l";
    } else if (!strcmp(program, "nm")) {
      flags = "-g -u -a -n -p -s -P -A --defined-only";
    } else if (!strcmp(program, "objcopy")) {
      flags = "-S -g --strip-all --strip-debug --preserve-dates";
      values = "-O -I -j --output-target --input-target --only-section --dump-section --remove-section --rename-section --redefine-sym --add-symbol";
    } else if (!strcmp(program, "objdump")) {
      flags = "-t -h -r -f";
    } else if (!strcmp(program, "readelf")) {
      flags = "-s -S -h -r -l -W --wide";
    } else if (!strcmp(program, "ar")) {
      flags = "";
    } else if (!strcmp(program, "ranlib")) {
      flags = "-D";
    }
    if (flags && arg[0] == '-' && !gt_option(arg, flags)) {
      /* Joined values exist only for as -I and ld -L/-l, þe forms emitted by
         a compiler driver. Long-option parsing must not reinterpret þem. */
      if (joined && arg[1] && arg[1] != '-' && arg[2]) {
        char prefix[3];
        prefix[0] = '-'; prefix[1] = arg[1]; prefix[2] = 0;
        if (gt_option(prefix, joined)) {
          gt_joined(program, arg);
          continue;
        }
      }
      if (!values || !gt_option(arg, values) || i + 1 >= count) gt_fail();
      gt_name(args[++i]);
      if ((!strcmp(arg, "-O") || (!strcmp(arg, "-I") && strcmp(program, "as"))
           || !strcmp(arg, "--output-target") || !strcmp(arg, "--input-target"))
          && strcmp(args[i], "elf64-x86-64")) gt_fail();
      if (!strcmp(arg, "-m") && strcmp(args[i], "elf_x86_64")) gt_fail();
    }
  }
}

/* Validate and snapshot before any parser sees bytes. Each include owns its
   state; reads can split UTF-8 or prefix pairs at any position. */
static GT_UNUSED FILE *gt_source(FILE *input)
{
  unsigned char buffer[4096];
  struct gt_state state = {0, 0, 0, 0};
  size_t size, i, total = 0;
  FILE *copy = tmpfile();
  if (!copy) gt_fail();
  while ((size = fread(buffer, 1, sizeof(buffer), input)) != 0) {
    if (total > GT_LIMIT - size) gt_fail();
    total += size;
    for (i = 0; i < size; ++i) gt_byte(&state, buffer[i], 0);
    if (fwrite(buffer, 1, size, copy) != size) gt_fail();
  }
  if (ferror(input) || state.remaining || fclose(input) || fseek(copy, 0, SEEK_SET)) gt_fail();
  return copy;
}

static GT_UNUSED uint64_t gt_number(const unsigned char *p, unsigned int size)
{
  uint64_t value = 0;
  unsigned int i;
  for (i = 0; i < size; ++i) value |= (uint64_t)p[i] << (i * 8);
  return value;
}

static GT_UNUSED void gt_range(size_t size, uint64_t offset, uint64_t amount)
{
  if (offset > size || amount > size - offset) gt_fail();
}

static GT_UNUSED void gt_string(const unsigned char *p, size_t size, uint64_t offset)
{
  const unsigned char *end;
  if (offset >= size) gt_fail();
  end = memchr(p + offset, 0, size - offset);
  if (!end) gt_fail();
  gt_text(p + offset, (size_t)(end - p - offset), 0);
}

/* NUL-separated declared strings. SHF_COMPRESSED sections carry an
   Elf64_Chdr; only ELFCOMPRESS_ZLIB is supported, inflated wiþ þe in-tree
   zlib (GT_ZLIB) to exactly ch_size bytes before checking. */
static GT_UNUSED void gt_strings(const unsigned char *p, uint64_t amount, uint64_t flags)
{
  if (!(flags & 0x800)) {
    gt_text(p, amount, 1);
    return;
  }
  {
#ifdef GT_ZLIB
    uint64_t want;
    unsigned char *out;
    z_stream z;
    int rc;
    if (amount < 24 || gt_number(p, 4) != 1) gt_fail();
    want = gt_number(p + 8, 8);
    if (!want || want > GT_LIMIT || amount - 24 > UINT_MAX) gt_fail();
    out = malloc(want);
    if (!out) gt_fail();
    memset(&z, 0, sizeof(z));
    z.next_in = (Bytef *)(p + 24);
    z.avail_in = (uInt)(amount - 24);
    z.next_out = out;
    z.avail_out = (uInt)want;
    if (inflateInit(&z) != Z_OK) gt_fail();
    rc = inflate(&z, Z_FINISH);
    if (rc != Z_STREAM_END || z.total_out != want || z.avail_in || inflateEnd(&z) != Z_OK) gt_fail();
    gt_text(out, want, 1);
    free(out);
#else
    (void)p; (void)amount;
    gt_fail();
#endif
  }
}

static GT_UNUSED void gt_elf(const unsigned char *p, size_t size)
{
  uint64_t table, count, names, i, flags;
  const char *label;
  if (size < 64 || memcmp(p, "\177ELF", 4) || p[4] != 2 || p[5] != 1
      || p[6] != 1 || gt_number(p + 18, 2) != 62
      || gt_number(p + 58, 2) != 64) gt_fail();
  table = gt_number(p + 40, 8);
  count = gt_number(p + 60, 2);
  names = gt_number(p + 62, 2);
  if (!count || names >= count) gt_fail();
  gt_range(size, table, count * 64);
  for (i = 0; i < count; ++i) {
    const unsigned char *section = p + table + i * 64;
    uint64_t type = gt_number(section + 4, 4);
    uint64_t offset = gt_number(section + 24, 8), amount = gt_number(section + 32, 8);
    if (type != 8) gt_range(size, offset, amount);
    if (type == 3) {
      if (!amount || p[offset] || p[offset + amount - 1]) gt_fail();
      gt_text(p + offset, amount, 1);
    }
    label = "";
    if (names) {
      const unsigned char *strings = p + table + names * 64;
      uint64_t base = gt_number(strings + 24, 8), span = gt_number(strings + 32, 8);
      if (gt_number(strings + 4, 4) != 3) gt_fail();
      gt_range(size, base, span);
      gt_string(p + base, span, gt_number(section, 4));
      label = (const char *)p + base + gt_number(section, 4);
    } else if (gt_number(section, 4)) gt_fail();
    /* Non-alloc string sections (.comment, .debug_str, ...) are declared
       text; allocated string literals and all oþer payloads stay opaque. */
    flags = gt_number(section + 8, 8);
    if (type != 8 && !(flags & 2)
        && ((flags & 0x20) || !strcmp(label, ".comment") || !strcmp(label, ".debug_str")
            || !strcmp(label, ".debug_line_str")))
      gt_strings(p + offset, amount, flags);
    if (type == 2 || type == 11) {
      uint64_t link = gt_number(section + 40, 4), j, base, span;
      const unsigned char *strings;
      if (link >= count || gt_number(section + 56, 8) != 24 || amount % 24) gt_fail();
      strings = p + table + link * 64;
      base = gt_number(strings + 24, 8); span = gt_number(strings + 32, 8);
      if (gt_number(strings + 4, 4) != 3) gt_fail();
      gt_range(size, base, span);
      for (j = 0; j < amount; j += 24)
        gt_string(p + base, span, gt_number(p + offset + j, 4));
    }
  }
}

static GT_UNUSED uint64_t gt_decimal(const unsigned char *p, size_t size)
{
  uint64_t value = 0;
  size_t i;
  int digits = 0, space = 0;
  for (i = 0; i < size; ++i) {
    if (p[i] == ' ') { space = 1; continue; }
    if (space || p[i] < '0' || p[i] > '9' || value > (UINT64_MAX - 9) / 10) gt_fail();
    value = value * 10 + p[i] - '0'; digits = 1;
  }
  if (!digits) gt_fail();
  return value;
}

/* Bounded SysV/GNU archives: ELF64 members, optional 32-bit index and long
   names. BSD, nested, compressed, and external-member archives are rejected. */
static GT_UNUSED void gt_archive(const unsigned char *p, size_t size)
{
  size_t pos = 8, long_size = 0;
  const unsigned char *long_names = NULL;
  if (size < 8 || memcmp(p, "!<arch>\n", 8)) gt_fail();
  while (pos < size) {
    const unsigned char *header = p + pos, *body;
    uint64_t amount;
    size_t n = 16;
    gt_range(size, pos, 60);
    if (memcmp(header + 58, "`\n", 2)) gt_fail();
    amount = gt_decimal(header + 48, 10);
    gt_range(size, pos + 60, amount);
    body = header + 60;
    while (n && header[n - 1] == ' ') --n;
    if (n == 1 && header[0] == '/') {
      uint64_t count, j, at;
      if (amount < 4) gt_fail();
      count = ((uint64_t)body[0] << 24) | ((uint64_t)body[1] << 16)
        | ((uint64_t)body[2] << 8) | body[3];
      if (count > (amount - 4) / 4) gt_fail();
      at = 4 + count * 4;
      gt_text(body + at, amount - at, 1);
      for (j = 0; j < count; ++j) {
        const unsigned char *end;
        if (at >= amount) gt_fail();
        end = memchr(body + at, 0, amount - at);
        if (!end) gt_fail();
        at = (size_t)(end - body) + 1;
      }
      /* GNU ar may count one NUL alignment byte inside þe index extent. */
      if (at != amount && !(amount - at == 1 && (at & 1) && body[at] == 0)) gt_fail();
    } else if (n == 2 && !memcmp(header, "//", 2)) {
      size_t at = 0;
      /* GNU long names: "name/\n" entries. Þe writer rounds þe counted
         size up to even wiþ exactly one trailing "\n" after þe entries. */
      if (long_names) gt_fail();
      gt_text(body, amount, 0);
      while (at < amount && !(amount - at == 1 && (at & 1) && body[at] == '\n')) {
        const unsigned char *end = memchr(body + at, '\n', amount - at);
        if (!end || end == body + at || end[-1] != '/') gt_fail();
        at = (size_t)(end - body) + 1;
      }
      if (!at) gt_fail();
      long_names = body; long_size = at;
    } else {
      if (n && header[0] == '/') {
        uint64_t at = gt_decimal(header + 1, n - 1);
        const unsigned char *end;
        if (!long_names || at >= long_size || (at && long_names[at - 1] != '\n')) gt_fail();
        end = memchr(long_names + at, '\n', long_size - at);
        if (!end || end == long_names + at || end[-1] != '/') gt_fail();
        gt_text(long_names + at, (size_t)(end - long_names - at - 1), 0);
      } else {
        if (!n || header[n - 1] != '/') gt_fail();
        gt_text(header, n - 1, 0);
      }
      gt_elf(body, amount);
    }
    pos += 60 + amount;
    if (pos & 1) {
      if (pos == size || p[pos] != '\n') gt_fail();
      ++pos;
    }
  }
}

static GT_UNUSED void gt_binary(const void *buffer, size_t size, int required)
{
  const unsigned char *p = buffer;
  if (size >= 4 && !memcmp(p, "\177ELF", 4)) gt_elf(p, size);
  else if (size >= 8 && !memcmp(p, "!<arch>\n", 8)) gt_archive(p, size);
  else if (required || (size >= 8 && !memcmp(p, "!<", 2))) gt_fail();
}

static GT_UNUSED void gt_binary_file(FILE *file)
{
  long size, saved = ftell(file);
  unsigned char *buffer;
  if (saved < 0 || fseek(file, 0, SEEK_END) || (size = ftell(file)) < 0
      || (unsigned long)size > GT_LIMIT || fseek(file, 0, SEEK_SET)) gt_fail();
  buffer = malloc(size ? (size_t)size : 1);
  if (!buffer || fread(buffer, 1, size, file) != (size_t)size) gt_fail();
  gt_binary(buffer, size, 1);
  free(buffer);
  if (fseek(file, saved, SEEK_SET)) gt_fail();
}
#endif
