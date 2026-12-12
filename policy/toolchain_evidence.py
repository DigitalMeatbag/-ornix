"""Reconstruct retained binutils data layouts from pinned source and objects."""
import hashlib
import json
import os
import re
import struct
import subprocess
import tempfile
import tarfile
from glyph import normalize
from toolchain_sources import SOURCES, fetch


def sha(data):
    return hashlib.sha256(data).hexdigest()


class Image:
    def __init__(self, data):
        self.data = data
        if data[:6] != b'\177ELF' + bytes([2, 1]):
            raise ValueError('Expected ELF64 little endian')
        table = struct.unpack_from('<Q', data, 40)[0]
        span, count, names = struct.unpack_from('<HHH', data, 58)
        if span != 64 or not count or names >= count or table + count * span > len(data):
            raise ValueError('Invalid ELF sections')
        self.sections = [struct.unpack_from('<IIQQQQIIQQ', data, table + i * span)
                         for i in range(count)]
        self.names = [self.string(names, v[0]) for v in self.sections]
        self.symbols = []
        for i, section in enumerate(self.sections):
            if section[1] != 2:
                continue
            if section[9] != 24 or section[5] % 24:
                raise ValueError('Invalid symbol layout')
            for pos in range(section[4], section[4] + section[5], 24):
                name, info, _, owner, value, size = struct.unpack_from('<IBBHQQ', data, pos)
                self.symbols.append(dict(name=self.string(section[6], name), info=info,
                                         section=owner, value=value, size=size, table=i))

    def string(self, section, offset):
        entry = self.sections[section]
        start, size = entry[4:6]
        if offset >= size or start + size > len(self.data):
            raise ValueError('String outside section')
        end = self.data.index(b'\0', start + offset, start + size)
        return self.data[start + offset:end].decode('utf8')

    def symbol(self, name):
        found = [v for v in self.symbols if v['name'] == name and v['size']]
        if len(found) != 1:
            raise ValueError('Expected unique sized symbol: ' + name)
        return found[0]

    def offset(self, symbol):
        section = self.sections[symbol['section']]
        return section[4] + symbol['value'] - section[3]

    def payload(self, symbol):
        pos = self.offset(symbol)
        result = self.data[pos:pos + symbol['size']]
        if len(result) != symbol['size']:
            raise ValueError('Object outside file')
        return result

    def cstring_at(self, address):
        found = [i for i, v in enumerate(self.sections)
                 if v[1] == 1 and v[3] <= address < v[3] + v[5]]
        if len(found) != 1:
            raise ValueError('Pointer does not resolve uniquely')
        i = found[0]
        return self.string(i, address - self.sections[i][3])


def main():
    manifest = json.load(open('/out/toolchain/binutils-seed.json'))
    build = manifest['build_directory']
    source = build.rsplit('/', 1)[0] + '/input/binutils-2.44'
    files = ['opcodes/i386-opc.h', 'opcodes/i386-tbl.h', 'opcodes/i386-mnem.h',
             'bfd/libbfd.h', 'bfd/reloc.c']
    item = next(v for v in SOURCES if v[0] == 'binutils-2.44.tar.xz')
    verified = fetch('/work/toolchain', item, offline=True)
    if verified != manifest['source']:
        raise ValueError('Pinned source manifest mismatch')
    archive = tarfile.open('/work/toolchain/' + item[0])
    try:
        for name in files:
            original = archive.extractfile('binutils-2.44/' + name).read()
            if original != open(source + '/' + name, 'rb').read():
                raise ValueError('Retained declaration differs from pinned archive: ' + name)
    finally:
        archive.close()
    probe = r'''
#include <stdio.h>
#include <stddef.h>
#include "i386-opc.h"
#define ARRAY_SIZE(a) (sizeof(a) / sizeof((a)[0]))
#include "i386-tbl.h"
int main(void) {
  printf("%zu %zu %zu %zu %zu %zu\n", sizeof(insn_template),
    offsetof(insn_template, opcode_modifier), offsetof(insn_template, cpu),
    offsetof(insn_template, cpu_any), offsetof(insn_template, operand_types),
    sizeof(i386_optab));
  FILE *f = fopen("table.bin", "wb");
  if (!f) return 2;
  if (fwrite(i386_optab, 1, sizeof(i386_optab), f) != sizeof(i386_optab)) return 3;
  return fclose(f) != 0;
}
'''
    os.makedirs('/out/toolchain/evidence', exist_ok=True)
    dest = '/out/toolchain/evidence'
    records = []
    wiþ = tempfile.TemporaryDirectory()
    try:
        folder = wiþ.name
        open(folder + '/probe.c', 'w').write(probe)
        subprocess.run(['gcc', '-I' + source + '/include', '-I' + source + '/opcodes',
                        folder + '/probe.c', '-o', folder + '/probe'], check=True)
        layout = list(map(int, subprocess.check_output([folder + '/probe'], cwd=folder).split()))
        table = open(folder + '/table.bin', 'rb').read()
        print('LAYOUT', layout)
        for name, object_name, pos in [('as', 'i386_optab', 1704112),
                                      ('ar', 'bfd_reloc_code_real_names', 1179104),
                                      ('objdump', 'bfd_reloc_code_real_names', 2665720)]:
            data = open('/out/toolchain/binutils/' + name, 'rb').read()
            image = Image(data)
            symbol = image.symbol(object_name)
            offset = image.offset(symbol)
            relative = pos - offset
            record = dict(tool=name, artifact_sha256=sha(data), object=symbol,
                          object_file_offset=offset, candidate_file_offset=pos,
                          relative_offset=relative, object_sha256=sha(image.payload(symbol)))
            if name == 'as':
                if image.payload(symbol) != table:
                    raise ValueError('Source reconstruction differs from actual instruction table')
                record.update(layout=layout, index=relative // layout[0],
                              field_offset=relative % layout[0], source_table_sha256=sha(table))
                if relative % layout[0] != 0:
                    raise ValueError('Candidate is outside mnemonic offset field')
                value = struct.unpack_from('<I', data, pos)[0]
                declarations = open(source + '/opcodes/i386-mnem.h').read()
                matches = re.findall(r'^#define (MN_\w+) (0x[0-9a-f]+)$', declarations, re.M)
                matches = [v for v in matches if int(v[1], 16) == value]
                if len(matches) != 1:
                    raise ValueError('Missing unique mnemonic offset declaration')
                macro = matches[0][0]
                entries = list(re.finditer(r'^  \{ (MN_\w+),[^\n]*',
                                           open(source + '/opcodes/i386-tbl.h').read(), re.M))
                entry = entries[relative // layout[0]]
                if entry.group(1) != macro:
                    raise ValueError('Instruction array index differs from mnemonic declaration')
                mnemonics = image.symbol('i386_mnemonics')
                payload = image.cstring_at(mnemonics['value'] + value)
                if payload != macro[3:]:
                    raise ValueError('Actual mnemonic differs from source')
                record.update(field='mnem_off', field_size=4, value=value, mnemonic=payload,
                              macro=macro, source_initializer=entry.group(),
                              source_line=1 + open(source + '/opcodes/i386-tbl.h').read()[:entry.start()].count('\n'))
                obj = Image(open(build + '/gas/config/tc-i386.o', 'rb').read())
                origin = obj.symbol('i386_optab')
                if obj.payload(origin) != table:
                    raise ValueError('Assembler input object table differs from reconstruction')
                for section in obj.sections:
                    if section[1] != 4 or section[7] != origin['section']:
                        continue
                    for at in range(section[4], section[4] + section[5], 24):
                        place = struct.unpack_from('<Q', obj.data, at)[0]
                        if origin['value'] <= place < origin['value'] + origin['size']:
                            raise ValueError('Unexpected relocation inside numeric instruction table')
                record.update(input_object_sha256=sha(obj.data), table_relocation_count=0)
                print('INSTRUCTION', record)
            else:
                if relative % 8 or symbol['size'] % 8:
                    raise ValueError('Unaligned pointer table candidate')
                index = relative // 8
                pointer = struct.unpack_from('<Q', data, pos)[0]
                text = image.cstring_at(pointer)
                declaration = open(source + '/bfd/libbfd.h').read()
                body = declaration.split('bfd_reloc_code_real_names[] = {', 1)[1].split('};', 1)[0]
                strings = re.findall(r'"([^"\n]*)"', body)
                if len(strings) * 8 != symbol['size'] or strings[index] != text:
                    raise ValueError('Pointer payload differs from source array')
                obj = Image(open(build + '/bfd/reloc.o', 'rb').read())
                origin = obj.symbol(object_name)
                relocations = []
                for section in obj.sections:
                    if section[1] != 4 or section[7] != origin['section']:
                        continue
                    for at in range(section[4], section[4] + section[5], 24):
                        place, info, addend = struct.unpack_from('<QQq', obj.data, at)
                        if place != origin['value'] + relative:
                            continue
                        target = [v for v in obj.symbols if v['table'] == section[6]][info >> 32]
                        actual = obj.string(target['section'], target['value'] + addend)
                        if info & 0xffffffff != 1 or actual != text:
                            raise ValueError('Pointer relocation does not match payload')
                        relocations.append(dict(type=1, offset=place, addend=addend,
                                                target=target, payload=actual))
                if len(relocations) != 1:
                    raise ValueError('Missing unique pointer relocation')
                linked = []
                for section in image.sections:
                    if section[1] != 4:
                        continue
                    for at in range(section[4], section[4] + section[5], 24):
                        place, info, addend = struct.unpack_from('<QQq', data, at)
                        if place == symbol['value'] + relative:
                            if info != 8 or addend != pointer:
                                raise ValueError('Linked pointer relocation differs from slot')
                            linked.append(dict(type=8, offset=place, addend=addend))
                if len(linked) != 1:
                    raise ValueError('Missing linked relative relocation')
                record.update(index=index, pointer=pointer, payload=text,
                              declaration_count=len(strings), relocation=relocations[0],
                              linked_relocation=linked[0], input_object_sha256=sha(obj.data),
                              source_line=1 + declaration[:declaration.index('"' + text + '"')].count('\n'))
                print('POINTER', record)
            records.append(record)
    finally:
        wiþ.cleanup()
    report = dict(schema=1, kind='exact retained binutils candidate evidence',
                  source=verified, pinned_declarations_verified=True,
                  build_directory=build, records=records,
                  sources=[dict(name=v, sha256=sha(open(source + '/' + v, 'rb').read())) for v in files])
    report['probe_sha256'] = sha(probe.encode())
    report['recipe_sha256'] = sha(open(__file__, 'rb').read())
    open(dest + '/candidates.json', 'w').write(normalize(
        (json.dumps(report, ensure_ascii=False, indent=2) + '\n').encode()).decode())


if __name__ == '__main__':
    main()
