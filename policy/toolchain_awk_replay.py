"""Differential host BusyBox replay only. No native utility acceptance."""
import argparse
import difflib
import os
import re
import subprocess
import tempfile
from os import makedirs
from glyph import normalize
from toolchain_as import digest, save, sha
from toolchain_recipe import inputs, pinned, projected, PROFILE
from toolchain_regen_plan import SCRIPTS, archive_members
import toolchain_preprocess as tp

EXTRA = 'config/i386/i386-passes.def'
PINS = {
    'optionlist': 'cac363b539246b0090c5775d9c8b86b928ae8bd47d6905de81a38ca0001fd0f3',
    'options.c': '506a163c979ed626bf1b265341b91888f8ee8e57791825a7e841d3cab9b4de21',
    'options.h': '114a3ad04b3b19744a6bf6f2e5d37f80e1756c49506b17176c0ed41a8f3a8332',
    'options-save.c': '688b5ce60a6de3663608b17131470fc36829ff40c65a5a7896a85c9e49978078',
    'pass-instances.def': '45e3cac242e6c26d52dae746adf3cc0b22bab9ec71dc872b6a8681b91aaf878f',
    'i386-builtin-types.inc': 'f27460d321a1b4e37c148a1552deae3523dcd29ee43c7bf567b13409cbe04994',
}


def recipes(options):
    if len(set(options)) != 13 or len(options) != 13:
        raise ValueError('Changed option inventory')
    common = ['-f', SCRIPTS[1], '-f', SCRIPTS[2], '-f']
    return {
        'optionlist': ['-f', SCRIPTS[0]] + options,
        'options.c': common + [SCRIPTS[3], '-v', 'header_name=config.h system.h coretypes.h options.h tm.h'],
        'options.h': common + [SCRIPTS[4]],
        'options-save.c': common + [SCRIPTS[5], '-v', 'header_name=config.h system.h coretypes.h tm.h'],
        'pass-instances.def': ['-f', SCRIPTS[6], 'passes.def', EXTRA],
        'i386-builtin-types.inc': ['-f', SCRIPTS[7], 'config/i386/i386-builtin-types.def'],
    }


def host_program(data, raw):
    # Borrow only þe actual host builtin token at verified call sites.
    token = 'lengþ'.encode()
    calls = [word for word in re.findall(rb'\b\w+(?=\s*\()', raw) if normalize(word) == token]
    if len(calls) != data.count(token) or len(set(calls)) > 1:
        raise ValueError('Unresolved builtin')
    if not calls:
        return data
    adapted, count = re.subn(rb'\b' + token + rb'(?=\s*\()', calls[0], data)
    if count != len(calls) or normalize(adapted) != data:
        raise ValueError('Invalid builtin projection')
    return adapted


def replay(base, dest):
    root, spec, plan = inputs(base)
    jobs = recipes(spec['option_inputs'])
    names = list(SCRIPTS) + spec['option_inputs'] + ['passes.def', EXTRA, 'config/i386/i386-builtin-types.def']
    if len(set(names)) != len(names) or set(spec['required_awk_scripts']) != {'gcc/' + n for n in SCRIPTS}:
        raise ValueError('Unexpected script set')
    _, members = archive_members({'gcc/' + EXTRA})
    extra = members['gcc/' + EXTRA]['raw']
    pinned(root + '/input/gcc-9.5.0/gcc/' + EXTRA, sha(extra))
    raw, canonical = {}, {}
    for n in names:
        if n == EXTRA:
            raw[n] = extra
            canonical[n] = tp.checked(n, normalize(extra))
        else:
            row, = [r for r in plan['archive_inputs'] if r['file'] == 'gcc/' + n]
            raw[n] = pinned(root + '/input/' + row['member'], row['raw_sha256'])
            canonical[n] = projected(root, plan, n)
    if os.access(dest, os.F_OK):
        raise ValueError('Retained replay')
    os.mkdir(dest)
    report = dict(accepted=False, tools_enabled=False, native=False, profile=PROFILE,
                  host_sha256=digest('/bin/busybox'), jobs=jobs, extra_sha256=sha(extra),
                  inputs={n: sha(d) for n, d in canonical.items()}, results={})
    for mode, files in [('original', raw), ('canonical', canonical)]:
        folder = tempfile.TemporaryDirectory()
        try:
            for n, data in files.items():
                file = folder.name + '/' + n
                makedirs(file.rsplit('/', 1)[0], exist_ok=True)
                if mode == 'canonical' and n in SCRIPTS:
                    data = host_program(data, raw[n])
                stream = open(file, 'xb')
                stream.write(data)
                stream.close()
            outputs = {}
            for product, args in jobs.items():
                stdin = outputs.get('optionlist', b'') if product[:7] == 'options' else b''
                proc = subprocess.run(['/bin/busybox', 'awk'] + args, cwd=folder.name, env={'LC_ALL':'C'},
                                      input=stdin, capture_output=True, timeout=60)
                data = outputs[product] = proc.stdout
                expected = pinned(root + '/build/gcc/' + product, PINS[product])
                if mode == 'canonical':
                    expected = normalize(expected)
                key = mode + '-' + product
                for suffix, content in [('', data), ('.log', proc.stderr)]:
                    stream = open(dest + '/' + key + suffix, 'xb')
                    stream.write(content)
                    stream.close()
                delta = list(difflib.unified_diff(expected.decode().splitlines(), data.decode().splitlines(), n=0))
                passed = not proc.returncode and not proc.stderr and data == expected
                report['results'][key] = dict(status=proc.returncode, stderr=sha(proc.stderr), actual=sha(data),
                                              expected=sha(expected), passed=passed, first_changes=delta[:10],
                                              canonical=normalize(data) == data and b'\0' not in data)
                print(key, passed, len(data), delta[:5])
        finally:
            folder.cleanup()
    save(dest + '/report.json', report)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base')
    parser.add_argument('dest')
    a = parser.parse_args()
    replay(a.base, a.dest)
    raise SystemExit(2)
