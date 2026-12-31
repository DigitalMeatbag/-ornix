"""Inventory upstream prerequisites only. Raw tools stay outside guests."""
import hashlib
import json
import re
import sys
import tarfile

from glyph import normalize
from toolchain_as import read_bytes, sha
from toolchain_lexer_seed import SOURCES
from toolchain_qualify import PIN
from toolchain_reference import read, require, digest


def inputs(base):
    pins = read(base+'/continuation-78.json', PIN)['sha256']
    builds = []
    for name in ('static', 'repeat'):
        f = 'lexer-'+name+'-78.log'
        log = read_bytes(base+'/'+f)
        require(sha(log) == pins[f], f)
        report = json.loads(log.splitlines()[-1])
        headers = sorted(v.decode() for v in re.findall(rb'^  GEN +(\S+)', log, re.M))
        require(len(headers) == len(set(headers)) == 43 and
                log.count(b'./stage1flex   -o stage1scan.c ./scan.l') == 1, f)
        for tool, item in report['tools'].items():
            require(not item['audit']['passed'] and
                    digest(base+'/lexer-'+name+'-78/'+tool) == item['audit']['sha256'], tool)
        builds.append((report, headers))
    require(builds[0] == builds[1], 'host build drift')
    report, headers = builds[0]
    result = {}
    for package, pin in SOURCES.items():
        tool = package.split('-')[0]
        archive = base+'/78-'+package+'.tar.gz'
        require(hashlib.sha512(read_bytes(archive)).hexdigest() == pin, package)
        item = report['tools'][tool]
        require(item['archive'] == pin, tool)
        files = {}
        bundle = tarfile.open(archive)
        try:
            for member in bundle:
                if member.isfile() and member.name.split('.')[-1] in ('c', 'l', 'y', 'h'):
                    require(member.name not in files, 'duplicate member')
                    files[member.name] = bundle.extractfile(member).read()
        finally:
            bundle.close()
        objects = {}
        for obj, value in item['objects'].items():
            folder, stem = obj[:-2].rsplit('/', 1)
            stem = re.sub('^(libm4_a|flex|stage1flex)-', '', stem)
            generated = stem == 'stage1scan'
            source = folder+'/'+('scan.l' if generated else stem+'.c')
            data = files[source]
            objects[obj] = dict(object_sha256=value, input=source, input_sha256=sha(data),
                                generated=generated, rename=normalize(source.encode()) != source.encode(),
                                edit=normalize(data) != data)
        result[tool] = dict(objects=objects, candidates=item['audit']['candidates'],
                            headers=headers if tool == 'm4' else [],
                            control={k: sha(v) for k, v in files.items() if k.rsplit('/', 1)[1] in
                                     ('parse.c', 'parse.h', 'parse.y', 'scan.l', 'scan.c', 'skel.c')})
    require(len(result['m4']['objects']) == 191 and len(result['flex']['objects']) == 42 and
            sum(r['generated'] for r in result['flex']['objects'].values()) == 1, 'lexer inventory')
    return dict(accepted=False, native=False, tools=result)


if __name__ == '__main__':
    print(json.dumps(inputs(sys.argv[1]), sort_keys=True))
    raise SystemExit(2)
