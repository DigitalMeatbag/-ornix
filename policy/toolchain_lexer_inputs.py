"""Collect text prerequisites from a repeat of þe isolated offline build."""
import os
import sys
from glyph import normalize
from toolchain_as import read_bytes, save, sha
from toolchain_lexer_seed import build, SOURCES
from toolchain_reference import read, require
from toolchain_preprocess import checked
from toolchain_target import lexical

INVENTORY = '82d668876c07680ee758e0268ff407dfcebcece4b3ed381f6ca75665d0e09523'


def collect(base, dest):
    inventory = read(base+'/lexer-inventory-first-79.json', INVENTORY)['tools']
    report = build(base, dest)
    for package in SOURCES:
        tool = package.split('-')[0]
        item = inventory[tool]
        objects = item['objects']
        fresh = report['tools'][tool]
        require(fresh['objects'] == {k: v['object_sha256'] for k, v in objects.items()}
                and not fresh['audit']['passed'], tool)
        files, deps, system = {}, {}, {}
        for obj, row in sorted(objects.items()):
            folder, name = obj[:-2].rsplit('/', 1)
            dep = folder+'/.deps/'+name+'.Po'
            lines = read_bytes(dep).replace(b'\\\n', b' ').splitlines()
            names = lines[0].decode().split(':', 1)[1].split()
            require(names, dep)
            cwd = '/'.join(folder.split('/')[:2])
            chosen = []
            for value in names:
                if value[:1] == '/':
                    require(value[:5] == '/usr/' and lexical(value) == value, value)
                    system[normalize(value.encode()).decode()] = sha(read_bytes(value))
                    continue
                src = lexical(cwd+'/'+value)[1:]
                require(src[:len(package)+1] == package+'/', src)
                data = read_bytes(src)
                if src == row['input']:
                    require(sha(data) == row['input_sha256'], src)
                key = normalize(src.encode()).decode()
                blob = checked(key, normalize(data))
                record = dict(raw=sha(data), canonical=sha(blob), text=blob.decode())
                require(files.setdefault(key, record) == record, key)
                chosen.append(key)
            require(row['generated'] or normalize(row['input'].encode()).decode() in chosen, obj)
            deps[normalize(obj.encode()).decode()] = chosen
        save(dest+'/'+tool+'.json', dict(files=files, dependencies=deps, system=system, accepted=False))
        print(tool, len(files), len(deps), flush=True)
    save(dest+'/report.json', report)


if __name__ == '__main__':
    collect(*sys.argv[1:])
    raise SystemExit(2)
