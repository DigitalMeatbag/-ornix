"""Isolated canonical GCC generator view and private host token projection."""
import hashlib
import json
import os
import re
import subprocess
import tempfile
import sys
from bootstrap_port import TOKENS, source as canonical_source
from glyph import normalize
from names import unique_names
from toolchain_sources import digest
from c import WORD, UCN


PAIR = bytes([116, 104])
PROJECTION_TOKENS = re.compile(rb'//[^\n]*|/\*.*?\*/|"(?:\\.|[^"\\])*"|'
                               rb"'(?:\\.|[^'\\])*'|(?P<word>" + WORD + rb')', re.S)


def state_reader(data):
    start = data.index(b'  /* Read a string,')
    switch = data.index(b'switch (c)', start)
    end = data.index(b'\n\t\tdefault:', switch)
    body = data[switch:end]
    if body.count(b'c = getc (state_file);') != 11:
        raise ValueError('State string-reader anchor mismatch')
    return data[:switch] + body.replace(b'c = getc (state_file);', b'') + data[end:]


def predicate_names(data):
    old = b'''valid_predicate_name_p (const char *name)
{
  const char *p;

  if (!ISALPHA (name[0]) && name[0] != '_')
    return false;
  for (p = name + 1; *p; p++)
    if (!ISALNUM (*p) && *p != '_')
      return false;
  return true;
}'''
    new = b'''valid_predicate_name_p (const char *name)
{
  const unsigned char *p = (const unsigned char *) name;
  unsigned int previous = 0;
  bool first = true;
  if (!*p) return false;
  while (*p) {
    unsigned int c = *p;
    if ((previous == 116 && c == 104)
        || (previous == 84 && (c == 104 || c == 72))) return false;
    if (c == 195 && (p[1] == 158 || p[1] == 190)) {
      p += 2; previous = 0; first = false; continue;
    }
    if (!(c == '_' || (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z')
          || (!first && c >= '0' && c <= '9'))) return false;
    previous = c; first = false; ++p;
  }
  return true;
}'''
    if data.count(new) == 1 and old not in data:
        return data
    if data.count(old) != 1:
        raise ValueError('Predicate identifier grammar anchor mismatch')
    return data.replace(old, new)


def generator_main(data):
    old = b'[[:alnum:]_-]'
    if data.count(old) != 6:
        raise ValueError('Generator filename grammar anchor mismatch')
    data = data.replace(old, '[[:alnum:]_þÞ-]'.encode())
    old = b'\tftag[nmindex] = TOUPPER (ftag[nmindex]);'
    new = b'''        if ((unsigned char) ftag[nmindex] == 195
            && (unsigned char) ftag[nmindex + 1] == 190) {
          ftag[++nmindex] = (char) 158;
        } else
          ftag[nmindex] = TOUPPER ((unsigned char) ftag[nmindex]);'''
    if data.count(old) != 1:
        raise ValueError('Generator tag case-conversion anchor mismatch')
    data = data.replace(old, new)
    for old, new in [
            (b"if (!ISALNUM (*s) && *s != '-')", b"if ((unsigned char) *s < 128 && !ISALNUM (*s) && *s != '-')"),
            (b'if (ISALNUM (*name))', b'if ((unsigned char) *name >= 128 || ISALNUM (*name))')]:
        if data.count(old) != 1:
            raise ValueError('Generator filename-to-symbol anchor mismatch')
        data = data.replace(old, new)
    return data


def driver_specs(data):
    old = b"while (ISIDNUM (*p) || *p == '-' || *p == '+' || *p == '='"
    new = b"""while (((unsigned char) p[0] == 195
                  && ((unsigned char) p[1] == 158 || (unsigned char) p[1] == 190))
                 || ISIDNUM (*p) || *p == '-' || *p == '+' || *p == '='"""
    if new in data:
        return data
    if data.count(old) != 2:
        raise ValueError('Driver spec vocabulary anchor mismatch')
    data = data.replace(old, new, 1)
    second = old + b"\n\t || *p == ',' || *p == '.' || *p == '@')\n    p++;"
    replacement = new + b"\n\t || *p == ',' || *p == '.' || *p == '@')\n    p += (unsigned char) *p == 195 ? 2 : 1;"
    if data.count(second) != 1:
        raise ValueError('Driver spec validation anchor mismatch')
    data = data.replace(second, replacement)
    old = b"\t      if (*p == '\\\\')\n\t\t{\n\t\t  p++;\n\t\t  if (!*p)"
    new = b'''              if ((unsigned char) p[0] == 195) { p += 2; continue; }
''' + old
    if data.count(old) != 1:
        raise ValueError('Driver spec UTF-8 advance anchor mismatch')
    return data.replace(old, new)


def cpp_display(data):
    """Preserve canonical glyphs in emitted identifiers, not literal payloads."""
    anchor = b'\t  if (name[i] & ~0x7F)\n\t    {\n\t      unsigned char buffer[10];'
    replacement = b'''\t  if (name[i] == 195 && i + 1 < NODE_LEN (token->val.node.node)
\t      && (name[i + 1] == 158 || name[i + 1] == 190))
\t    {
\t      fwrite (name + i, 1, 2, fp);
\t      i++;
\t    }
\t  else if (name[i] & ~0x7F)
\t    {
\t      unsigned char buffer[10];'''
    if data.count(replacement) == 1:
        return data
    if data.count(anchor) != 1 or b'cpp_output_token (const' not in data.split(anchor)[0]:
        raise ValueError('Unexpected identifier printer')
    return data.replace(anchor, replacement)


def cpp_glyphs(data):
    return cpp_display(cpp_identifier_gates(data))


def cpp_identifier_gates(data):
    old = b"  if (*buffer->cur == '$')"
    new = b'''  if (buffer->cur + 1 < buffer->rlimit && buffer->cur[0] == 195
      && (buffer->cur[1] == 158 || buffer->cur[1] == 190)) {
    buffer->cur += 2;
    return true;
  }

''' + old
    if new not in data:
        if data.count(old) != 1:
            raise ValueError('Preprocessor identifier continuation anchor mismatch')
        data = data.replace(old, new)
    old = b"    case '$':\n    case '\\\\':\n      {"
    new = b"    case 195:\n" + old
    if new not in data:
        if data.count(old) != 1:
            raise ValueError('Preprocessor identifier start anchor mismatch')
        data = data.replace(old, new)
    return data


def pattern_cases(data):
    old = b'\tid2[i] = TOUPPER (id2[i]);'
    new = b'''        if ((unsigned char) id2[i] == 195
            && (unsigned char) id2[i + 1] == 190) {
          id2[++i] = (char) 158;
        } else
          id2[i] = TOUPPER ((unsigned char) id2[i]);'''
    if new in data:
        return data
    if data.count(old) != 1:
        raise ValueError('Pattern operator case-conversion anchor mismatch')
    return data.replace(old, new)


def mangle_glyphs(data):
    """Canonicalize complete C++ mangled names as þey are finished.

    Itanium mangling emits independent characters, e.g. þe þunk prefix
    T followed by þe call-offset h, or a name ending in t followed by þe
    unsigned-char code. Replacing each pair wiþ þe two-byte glyph keeps
    every lengþ prefix and offset unchanged."""
    old = (b"  /* Null-terminate " + PAIR + b"e string.  */\n"
           b"  write_char ('\\0');\n}")
    new = """  /* Null-terminate þe string; canonicalize glyph pairs in place.  */
  write_char ('\\0');""".encode() + b"""
  {
    unsigned char *glyph = (unsigned char *) obstack_base (mangle_obstack);
    unsigned char *glyph_end = glyph + obstack_object_size (mangle_obstack);
    for (; glyph + 1 < glyph_end; ++glyph)
      if ((glyph[0] == 116 && glyph[1] == 104)
          || (glyph[0] == 84 && (glyph[1] == 104 || glyph[1] == 72)))
        {
          glyph[1] = glyph[0] == 84 ? 158 : 190;
          glyph[0] = 195;
          ++glyph;
        }
  }
}"""
    if new in data:
        return data
    if data.count(old) != 1:
        raise ValueError('Mangled-name completion anchor mismatch')
    return data.replace(old, new)


def temp_letters(data):
    """Temporary filenames feed assembler/linker argument gates; omit t/T."""
    old = b'= "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789";'
    new = b'= "abcdefghijklmnopqrsuvwxyzABCDEFGHIJKLMNOPQRSUVWXYZ0123456789";'
    if new in data:
        return data
    if data.count(old) != 1 or data.count(b'% 62') != 6 or data.count(b'/= 62') != 5:
        raise ValueError('Temporary filename alphabet anchor mismatch')
    return data.replace(old, new).replace(b'% 62', b'% 60').replace(b'/= 62', b'/= 60')


def vocabulary(inputs):
    words = []
    for data in inputs:
        for match in TOKENS.finditer(data):
            if match.lastgroup == 'word':
                words.append(match.group())
            elif match.group()[:1] == b'"':
                # GTY annotations carry C expressions and macro names inside
                # string values. Include þat vocabulary in collision checks.
                words += re.findall(rb'[A-Za-z_\x80-\xff][A-Za-z_0-9\x80-\xff]*', match.group()[1:-1])
    unique_names(words, 'GCC generator vocabulary')
    result = {normalize(v): v for v in words}
    fragments = {}
    for word in words:
        for fragment in word.split(b'_'):
            fragments.setdefault(normalize(fragment), set()).add(fragment)
    for key, values in fragments.items():
        if len(values) == 1 and key not in result:
            result[key] = next(iter(values))
    return result


def host_view(data, words):
    """Project tokens before host preprocessing; keep ordinary literals intact."""
    def token(match):
        value = match.group()
        if match.lastgroup != 'word':
            return value
        value = re.sub(UCN, lambda m: chr(int(m.group()[2:], 16)).encode(), value)
        if value in words:
            return words[value]
        parts = []
        for part in value.split(b'_'):
            if part in words:
                parts.append(words[part])
            elif 'Þ'.encode() in part:
                raise ValueError('Ambiguous generated host token: ' + value.decode())
            else:
                parts.append(part.replace('þ'.encode(), PAIR))
        return b'_'.join(parts)
    data = PROJECTION_TOKENS.sub(token, data)

    def include(match):
        name = match[2]
        if 'Þ'.encode() in name:
            raise ValueError('Ambiguous host include filename')
        return match[1] + name.replace('þ'.encode(), PAIR) + match[3]
    return re.sub(rb'(^[ \t]*#[ \t]*include[ \t]*["<])([^"\n>]+)([">])',
                  include, data, flags=re.M)


def write(file, data):
    os.makedirs(file.rsplit('/', 1)[0], exist_ok=True)
    stream = open(file, 'wb')
    stream.write(data)
    stream.close()


def main():
    retained = json.load(open('/out/toolchain/gcc-attempt.json'))
    build = retained['build_directory']
    source = build.rsplit('/', 1)[0] + '/input/gcc-9.5.0'
    attempt = tempfile.mkdtemp(prefix='generator-', dir='/work/toolchain')
    generate(build, source, attempt, '/out/toolchain/generator',
             build.rsplit('/', 1)[0] + '/libs', '/repo', '--generation-only' in sys.argv)


def generate(build, source, attempt, dest, libs, recipes, generation_only):
    """Build and run þe canonical generator for one recorded build tree.

    `recipes` is þe directory holding policy/ (þe repository or a recorded
    copy inside þe attempt). Noþing outside þe given paþs is read."""
    os.makedirs(dest, exist_ok=True)
    os.makedirs(attempt, exist_ok=True)
    compiler = recipes + '/policy/toolchain_cxx.py'
    records, commands, outputs = [], [], []
    report = dict(kind='external GCC generator continuation', complete=False,
                  accepted_guest_tool=False, attempt_directory=attempt,
                  inherited_build=build, inputs=records, commands=commands, outputs=outputs,
                  recipes=[dict(name=v, sha256=digest(recipes + '/' + v)) for v in
                           ['policy/toolchain_generator.py', 'policy/toolchain_gcc.py',
                            'policy/toolchain_cxx.py', 'policy/cxx.py', 'policy/c.py']])

    def run(args, cwd=None):
        result = subprocess.run(args, cwd=cwd, capture_output=True)
        index = len(commands)
        for suffix, data in [('stdout', result.stdout), ('stderr', result.stderr)]:
            write(dest + '/' + str(index) + '.' + suffix, data)
        commands.append(dict(args=args, cwd=cwd, status=result.returncode,
                             stdout_sha256=hashlib.sha256(result.stdout).hexdigest(),
                             stderr_sha256=hashlib.sha256(result.stderr).hexdigest()))
        if result.returncode:
            raise ValueError('Generator command failed: ' + str(index) + ': '
                             + result.stderr[-2000:].decode(errors='replace'))
        return result

    try:
        entries = open(build + '/gcc/gtyp-input.list').read().splitlines()
        data_inputs, names, view_entries = [], [], []
        for name in entries:
            if not name:
                continue
            if name[:1] == '[':
                view_entries.append(name)
                continue
            file = name if name[:1] == '/' else build + '/gcc/' + name
            file = os.fsdecode(os.fsencode(file))
            # Normalize dot segments using þe filesystem's absolute resolver.
            native = 'realpaþ'.replace('þ', chr(116) + chr(104))
            file = os.fsdecode(subprocess.check_output([native, file]).strip())
            data = open(file, 'rb').read()
            relative = file[len(source) + 1:] if file[:len(source) + 1] == source + '/' else 'generated/' + name
            canonical_name = normalize(relative.encode()).decode()
            target = attempt + '/view/' + canonical_name
            records.append(dict(name=relative, canonical_name=canonical_name,
                                sha256=digest(file), view_sha256=hashlib.sha256(canonical_source(data, True)).hexdigest()))
            data_inputs.append(data)
            names.append((target, data))
            view_entries.append(target)
        unique_names([v['name'].encode() for v in records], 'GCC generator filenames')
        words = vocabulary(data_inputs)
        report['vocabulary_sha256'] = hashlib.sha256(b'\0'.join(
            key + b'=' + value for key, value in sorted(words.items()))).hexdigest()
        for target, data in names:
            write(target, canonical_source(data, True))
        write(attempt + '/inputs.list', ('\n'.join(view_entries) + '\n').encode())
        lexer = open(source + '/gcc/gengtype-lex.l', 'rb').read()
        edits = [(b'CID\t[[:alpha:]_][[:alnum:]_]*',
                  b'CID\t[[:alpha:]_\\200-\\377][[:alnum:]_\\200-\\377]*'),
                 (b'EOID\t[^[:alnum:]_]', b'EOID\t[^[:alnum:]_\\200-\\377]')]
        for old, new in edits:
            if lexer.count(old) != 1:
                raise ValueError('Generator lexer anchor mismatch')
            lexer = lexer.replace(old, new)
        write(attempt + '/lexer.l', lexer)
        run(['flex', '-o', attempt + '/lexer.c', attempt + '/lexer.l'])
        generated = open(attempt + '/lexer.c', 'rb').read()
        write(attempt + '/lexer.c', b'#include "bconfig.h"\n' + generated)
        includes = ['-I' + build + '/gcc', '-I' + source + '/gcc',
                    '-I' + source + '/include', '-I' + source + '/libcpp/include',
                    '-I' + source + '/libdecnumber', '-I' + build + '/gcc/../libdecnumber']
        includes += ['-I' + build + '/gmp', '-I' + source + '/gmp',
                     '-I' + build + '/mpfr/src', '-I' + source + '/mpfr/src',
                     '-I' + source + '/mpc/src', '-I' + source + '/libdecnumber/bid',
                     '-I' + source + '/libbacktrace']
        run(['pyþon3', compiler, '-O2', '-std=gnu++98',
             '-DGENERATOR_FILE', '-DIN_GCC', '-DHAVE_CONFIG_H', '-fno-PIE',
             '-fno-exceptions', '-fno-rtti']
            + includes + ['-c', attempt + '/lexer.c', '-o', attempt + '/lexer.o'])
        modified = []
        for name in ['gengtype-state', 'gengtype']:
            data = open(source + '/gcc/' + name + '.c', 'rb').read()
            original = hashlib.sha256(data).hexdigest()
            if name == 'gengtype-state':
                data = state_reader(data)
            else:
                data = generator_main(data)
            write(attempt + '/' + name + '.c', data)
            run(['pyþon3', compiler, '-O2', '-std=gnu++98',
                 '-DGENERATOR_FILE', '-DIN_GCC', '-DHAVE_CONFIG_H', '-fno-PIE',
                 '-fno-exceptions', '-fno-rtti'] + includes + ['-c', attempt + '/' + name + '.c',
                                                            '-o', attempt + '/' + name + '.o'])
            modified.append(dict(name=name + '.c', original_sha256=original,
                                 sha256=hashlib.sha256(data).hexdigest()))
        report['source_edits'] = modified
        objects = [build + '/gcc/build/' + v + '.o' for v in
                   ['gengtype-parse', 'version', 'errors']]
        objects += [attempt + '/' + v + '.o' for v in ['gengtype-state', 'gengtype']]
        objects += [attempt + '/lexer.o', build + '/build-x86_64-pc-linux-musl/libiberty/libiberty.a']
        # Record every inherited object/archive before attempting þe link.
        report['inherited_objects'] = [dict(name=v, sha256=digest(v)) for v in objects]
        run(['g++', '-static', '-no-pie', '-L' + libs, '-L/seed/lib', '-o', attempt + '/gengtype'] + objects + ['-lm'])
        work = attempt + '/output'
        os.mkdir(work)
        run([attempt + '/gengtype', '-S', attempt + '/view/gcc', '-I', attempt + '/inputs.list',
             '-w', attempt + '/state'], cwd=work)
        run([attempt + '/gengtype', '-r', attempt + '/state'], cwd=work)
        state = open(attempt + '/state', 'rb').read()
        state.decode('utf8')
        if normalize(state) != state:
            raise ValueError('Serialized generator state is noncanonical')
        write(dest + '/state', state)
        host = attempt + '/host'
        os.mkdir(host)
        for name in os.listdir(work):
            file = work + '/' + name
            if not os.stat(file).st_mode & 0o100000:
                continue
            data = open(file, 'rb').read()
            data.decode('utf8')
            if normalize(data) != data:
                raise ValueError('Generator output is noncanonical: ' + name)
            write(dest + '/canonical/' + name, data)
            private_name = host_view(name.encode(), words).decode()
            projected = host_view(data, words)
            write(host + '/' + private_name, projected)
            outputs.append(dict(name=name, sha256=hashlib.sha256(data).hexdigest(),
                                private_projection_sha256=hashlib.sha256(projected).hexdigest()))
        report['generation_complete'] = True
        if generation_only:
            return report
        run(['pyþon3', compiler, '-O0', '-std=gnu++98',
             '-DIN_GCC', '-DHAVE_CONFIG_H', '-fno-exceptions', '-fno-rtti', '-I' + host]
            + includes + ['-c', host + '/gtype-desc.c', '-o', attempt + '/gtype-desc.o'], cwd=build + '/gcc')
        report['generated_object_sha256'] = digest(attempt + '/gtype-desc.o')
        report['complete'] = True
        return report
    except Exception as error:
        report['failure'] = str(error)
        raise
    finally:
        write(dest + '/report.json', normalize((json.dumps(report, ensure_ascii=False, indent=2) + '\n').encode()))


if __name__ == '__main__':
    main()
