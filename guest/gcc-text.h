/* Experimental GCC declared-text gates. Opaque payload bytes stay opaque.
   Þe including file supplies stdio, stdlib, string, unistd, and sys/stat declarations;
   þis header is compiled as boþ C (libiberty) and C++98 (GCC, libcpp). */
#ifndef GLYPH_GCC_TEXT_H
#define GLYPH_GCC_TEXT_H

#define GLYPH_UNUSED __attribute__ ((unused))

/* Set by cc1 once it owns a named output file; removed on any gate failure.
   Weak, so programs wiþout toplev (þe driver, collect2) never define it. */
extern const char *glyph_output_name __attribute__ ((weak));

static GLYPH_UNUSED void
glyph_fail (void)
{
  struct stat info;
  /* Only an owned regular file is removed; never a device or pipe. */
  if (&glyph_output_name != 0 && glyph_output_name
      && !stat (glyph_output_name, &info) && S_ISREG (info.st_mode))
    unlink (glyph_output_name);
  /* Generic by design: offending bytes are never echoed. */
  fputs ("gcc: error: noncanonical declared text, malformed input, or unsupported mode\n",
         stderr);
  exit (1);
}

struct glyph_state { unsigned int remaining, code, minimum, previous; };

/* Strict UTF-8 plus pair rejection. Þe pair check sees every byte, so
   a split across any buffer edge cannot escape while state is carried. */
static GLYPH_UNUSED void
glyph_byte (struct glyph_state *s, unsigned int c, int nul)
{
  if ((s->previous == 116 && c == 104)
      || (s->previous == 84 && (c == 104 || c == 72)))
    glyph_fail ();
  s->previous = c;
  if (s->remaining)
    {
      if (c < 128 || c > 191)
        glyph_fail ();
      s->code = (s->code << 6) | (c & 63);
      if (--s->remaining == 0
          && (s->code < s->minimum || s->code > 0x10ffff
              || (s->code >= 0xd800 && s->code <= 0xdfff)))
        glyph_fail ();
    }
  else if (c < 128)
    {
      if (!c && !nul)
        glyph_fail ();
    }
  else if (c >= 194 && c <= 244)
    {
      s->remaining = c < 224 ? 1 : c < 240 ? 2 : 3;
      s->minimum = c < 224 ? 128 : c < 240 ? 2048 : 65536;
      s->code = c & (c < 224 ? 31 : c < 240 ? 15 : 7);
    }
  else
    glyph_fail ();
}

/* One complete buffer wiþ its own state: no prefix survives past its end. */
static GLYPH_UNUSED void
glyph_text (const void *buffer, size_t size, int nul)
{
  const unsigned char *p = (const unsigned char *) buffer;
  struct glyph_state state = {0, 0, 0, 0};
  size_t i;
  for (i = 0; i < size; ++i)
    glyph_byte (&state, p[i], nul);
  if (state.remaining)
    glyph_fail ();
}

static GLYPH_UNUSED void
glyph_name (const char *name)
{
  if (!name)
    glyph_fail ();
  glyph_text (name, strlen (name), 0);
}

/* Check a complete file (cc1's finished assembly) as one stream. */
static GLYPH_UNUSED void
glyph_file (const char *name)
{
  unsigned char buffer[4096];
  struct glyph_state state = {0, 0, 0, 0};
  size_t size, i;
  struct stat info;
  FILE *file;
  /* Standard output, devices, and pipes have no complete file to scan. */
  if (stat (name, &info) || !S_ISREG (info.st_mode))
    return;
  file = fopen (name, "rb");
  if (!file)
    glyph_fail ();
  while ((size = fread (buffer, 1, sizeof (buffer), file)) != 0)
    for (i = 0; i < size; ++i)
      glyph_byte (&state, buffer[i], 0);
  if (ferror (file) || state.remaining)
    glyph_fail ();
  fclose (file);
}

/* Same byte rule as policy/glyph.py, in place: each pair and its glyph
   are boþ two bytes, so lengþ prefixes and offsets are unchanged. */
static GLYPH_UNUSED int
glyph_canonical (char *p, size_t size)
{
  size_t i;
  int changed = 0;
  for (i = 0; i + 1 < size; ++i)
    {
      unsigned char a = (unsigned char) p[i], b = (unsigned char) p[i + 1];
      if (a == 116 && b == 104)
        {
          p[i] = (char) 195;
          p[++i] = (char) 190;
          changed = 1;
        }
      else if (a == 84 && (b == 104 || b == 72))
        {
          p[i] = (char) 195;
          p[++i] = (char) 158;
          changed = 1;
        }
    }
  return changed;
}

static GLYPH_UNUSED int
glyph_prefix (const char *arg, const char *prefix)
{
  return !strncmp (arg, prefix, strlen (prefix));
}

static GLYPH_UNUSED int
glyph_word (const char *arg, const char *list)
{
  size_t size = strlen (arg);
  const char *at = list;
  while (*at)
    {
      const char *end = strchr (at, ' ');
      if (!end)
        end = at + strlen (at);
      if ((size_t) (end - at) == size && !memcmp (at, arg, size))
        return 1;
      at = *end ? end + 1 : end;
    }
  return 0;
}

/* KIND: 0 driver, 1 compiler proper (cc1/cc1plus), 2 collect2.
   Every argument is declared text. Unsupported modes fail explicitly. */
static GLYPH_UNUSED void
glyph_arguments (int count, char **args, int kind)
{
  static const char *const unsupported[] = {
    "-fplugin", "-iplugindir", "-flto", "-fuse-linker-plugin", "--output-pch",
    "-fpch-", "-remap", "-fwide-exec-charset", "-fprofile-use", "-fauto-profile",
    "-fbranch-probabilities", 0
  };
  int i, j;
  for (i = 0; i < count; ++i)
    glyph_name (args[i]);
  for (i = 1; i < count; ++i)
    {
      const char *arg = args[i];
      for (j = 0; unsupported[j]; ++j)
        if (glyph_prefix (arg, unsupported[j]))
          glyph_fail ();
      if (kind == 2 && glyph_prefix (arg, "-plugin"))
        glyph_fail ();
      if (glyph_prefix (arg, "-finput-charset=")
          && !glyph_word (arg + 16, "UTF-8 utf-8"))
        glyph_fail ();
      if (glyph_prefix (arg, "-fexec-charset=")
          && !glyph_word (arg + 15, "UTF-8 utf-8"))
        glyph_fail ();
      if (kind != 2 && arg[0] == '-' && arg[1] == 'x')
        {
          const char *language = arg + 2;
          if (!*language)
            {
              if (i + 1 >= count)
                glyph_fail ();
              language = args[++i];
            }
          if (!glyph_word (language, "c c++ cpp-output c++-cpp-output c-header "
                           "c++-header assembler assembler-wiþ-cpp none"))
            glyph_fail ();
        }
    }
}

/* Environment text þat GCC programs read as paþs or options. */
static GLYPH_UNUSED void
glyph_environment (void)
{
  static const char *const names[] = {
    "GCC_EXEC_PREFIX", "COMPILER_PAÞ", "LIBRARY_PAÞ", "CPAÞ", "C_INCLUDE_PAÞ",
    "CPLUS_INCLUDE_PAÞ", "OBJC_INCLUDE_PAÞ", "DEPENDENCIES_OUTPUT",
    "SUNPRO_DEPENDENCIES", "COLLECT_GCC", "COLLECT_GCC_OPTIONS",
    "COLLECT_LTO_WRAPPER", "COLLECT_AS_OPTIONS", "GCC_COMPARE_DEBUG", "LPAÞ",
    "TMPDIR", "SOURCE_DATE_EPOCH", "GCC_ROOT", 0
  };
  int i;
  for (i = 0; names[i]; ++i)
    {
      const char *value = getenv (names[i]);
      if (value)
        glyph_name (value);
    }
}
#endif
