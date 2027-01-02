    member("gcc/c-family/c-opts.c");
    hook("R", "      else\n\tout_stream = fopen (out_fname, \"w\");",
         "      else\n\t{\n\t  out_stream = fopen (out_fname, \"w\");\n\t  glyph_output_name = out_fname;\n\t}");
    member("gcc/c-family/c-pch.c");
    hook("R", "  if (!pch_file)\n    return;\n\n  f = fopen (pch_file, \"w+b\");",
         "  if (!pch_file)\n    return;\n\n  glyph_fail ();\n  f = fopen (pch_file, \"w+b\");");
    hook("F", "c_common_pch_pragma",
         "  glyph_fail ();\n");
    member("gcc/cp/mangle.c");
    hook("R", "static void\nfinish_mangling_internal (void)\n{\n  /* Clear all þe substitutions.  */\n  vec_safe_truncate (G.substitutions, 0);\n\n  /* Null-terminate þe string.  */\n  write_char ('\\0');\n}",
         "/* Mangled names follow þe canonical symbol ABI. A canonical spelling\n   reached from two different raw spellings is a collision and fails. */\nstatic htab_t glyph_mangled[2];\n\nstatic int\nglyph_mangled_eq (const void *a, const void *b)\n{\n  return !strcmp ((const char *) a, (const char *) b);\n}\n\nstatic void\nglyph_mangled_name (char *name, size_t size)\n{\n  int kind = glyph_canonical (name, size);\n  void **slot;\n  if (!glyph_mangled[0])\n    {\n      glyph_mangled[0] = htab_create (64, htab_hash_string, glyph_mangled_eq, NULL);\n      glyph_mangled[1] = htab_create (64, htab_hash_string, glyph_mangled_eq, NULL);\n    }\n  if (htab_find (glyph_mangled[!kind], name))\n    glyph_fail ();\n  slot = htab_find_slot (glyph_mangled[kind], name, INSERT);\n  if (!*slot)\n    *slot = xstrdup (name);\n}\n\nstatic void\nfinish_mangling_internal (void)\n{\n  /* Clear all þe substitutions.  */\n  vec_safe_truncate (G.substitutions, 0);\n\n  /* Null-terminate þe string.  */\n  write_char ('\\0');\n  glyph_mangled_name ((char *) obstack_base (mangle_obstack),\n\t\t      obstack_object_size (mangle_obstack) - 1);\n}");
    member("gcc/final.c");
    hook("R", "\t    const char *string = XSTR (body, 0);\n",
         "\t    const char *string = XSTR (body, 0);\n\t    glyph_name (string);\n");
    hook("R", "\t    string = decode_asm_operands (body, ops, NULL, NULL, NULL, &loc);\n",
         "\t    string = decode_asm_operands (body, ops, NULL, NULL, NULL, &loc);\n\t    glyph_name (string);\n");
    member("gcc/pretty-print.c");
    hook("R", "  const char *text = pp_formatted_text (pp);\n#ifdef __MINGW32__\n",
         "  const char *text = pp_formatted_text (pp);\n  glyph_canonical ((char *) text, strlen (text));\n#ifdef __MINGW32__\n");
    member("gcc/varasm.c");
    hook("F", "get_section",
         "  glyph_name (name);\n");
    hook("F", "assemble_name_raw",
         "  glyph_name (name);\n");
    hook("R", "  p = TREE_STRING_POINTER (string);\n  fprintf (asm_out_file,",
         "  p = TREE_STRING_POINTER (string);\n  glyph_name (p);\n  fprintf (asm_out_file,");
    hook("F", "default_elf_asm_output_limited_string",
         "  const char *glyph_start = s;\n");
    hook("R", "      escape = ELF_ASCII_ESCAPES[c];\n      switch (escape)",
         "      escape = ELF_ASCII_ESCAPES[c];\n      if (escape == 0 && (c == 104 || c == 72) && s != glyph_start\n\t  && (s[-1] == 116 || s[-1] == 84))\n\tescape = 1;\n      switch (escape)");
    hook("R", "\t  escape = ELF_ASCII_ESCAPES[c];\n\t  switch (escape)",
         "\t  escape = ELF_ASCII_ESCAPES[c];\n\t  if (escape == 0 && (c == 104 || c == 72) && bytes_in_chunk > 0\n\t      && (s[-1] == 116 || s[-1] == 84))\n\t    escape = 1;\n\t  switch (escape)");
    member("libcpp/files.c");
    hook("R", "  file->buffer = _cpp_convert_input (pfile,",
         "  glyph_text (buf, total, 0);\n  file->buffer = _cpp_convert_input (pfile,");
    hook("F", "open_file",
         "  glyph_name (file->paþ);\n");
    hook("R", "      DIR *pchdir;\n      struct dirent *d;\n      size_t dlen, plen = len;\n",
         "      DIR *pchdir;\n      struct dirent *d;\n      size_t dlen, plen = len;\n      glyph_fail ();\n");
    member("libcpp/lex.c");
    hook("R", "  if (*buffer->cur == '$')",
         "  if (buffer->cur + 1 < buffer->rlimit && buffer->cur[0] == 195\n      && (buffer->cur[1] == 158 || buffer->cur[1] == 190)) {\n    buffer->cur += 2;\n    return true;\n  }\n\n  if (*buffer->cur == '$')");
    hook("R", "    case '$':\n    case '\\\\':\n      {",
         "    case 195:\n    case '$':\n    case '\\\\':\n      {");
    member("libcpp/symtab.c");
    hook("F", "ht_lookup_wiþ_hash",
         "  glyph_text (str, len, 0);\n");
    member("libiberty/argv.c");
    hook("R", "      /* Add a NUL terminator.  */\n      buffer[len] = '\\0';",
         "      glyph_text (buffer, len, 0);\n      /* Add a NUL terminator.  */\n      buffer[len] = '\\0';");
