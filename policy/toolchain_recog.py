"""Private decision-tree generator and recognition result labels."""
import re
from toolchain_as import sha
from toolchain_consume import manifest, pinned
from toolchain_md import LOG
import toolchain_attrtab as tables
import toolchain_joins as joins
import toolchain_md_headers as headers
import toolchain_rtl as rtl

PROGRAMS = ('genrecog',)
FILE = 'insn-recog.c'
RAW = {FILE: 'e6bab62709ab23a52ad4995911f147f8d59cb36147cd54bf9bdead4915c407c1'}
CANONICAL = {FILE: '07fdc58b13c076543e1f5d874258a90ad15dbb45bc44503f2b34eab37ffdc23f'}
RETURN = re.compile(rb' +return ([0-9]+); ' + tables.LABEL.pattern)


def project(base, data):
    projected, report = tables.project({FILE: data}, tables.extractor(base), RETURN)
    if (report['changes'] != {FILE: 20} or report['labels'] != 5339 or len(report['codes']) != 17 or
            sha(projected[FILE]) != CANONICAL[FILE]):
        raise ValueError('Changed recognizer projection')
    return projected[FILE], report


def build_inputs(base, root, flags):
    raw = pinned(root + '/build/gcc/' + FILE, RAW[FILE])
    _, report = project(base, raw)
    files, info = headers.build_inputs(base, root, flags, PROGRAMS)
    return files, dict(info, projection=report, index=tables.INDEX)


BUILD = 'rtl-233-98'
AUDIT = '34eb74ede09ea3a68c9737738bef04158b6899fca800a6bbf9850c8d56b27130'
RECIPES = (('genrecog', '> tmp-recog.c', 'tmp-recog.c'),)


def execution_inputs(base, root, args):
    stored = manifest(base, BUILD + '/guest/rtl-audit.json', AUDIT)
    fresh, outputs = rtl.verify(base, base + '/' + BUILD, 233)
    if stored != fresh or not fresh['probe_passed']:
        raise ValueError('Unverified recognizer ELF')
    return joins.machine_plan(base, root, args, outputs, RECIPES, RAW, CANONICAL, AUDIT, fresh['artifacts'])


def execute_steps(args):
    return joins.execute_steps(args, PROGRAMS, RECIPES, RAW)


STATISTICS = '3fdfd5bfa9b4bc771eaa603c41c41d2549d6d61d3647c7c9108d4e8a924f5f61'


def statistics(base):
    lines = pinned(base + '/seed-23/build.log', LOG).splitlines()
    rows = [lines[7998], *lines[8010:8017], *lines[8018:8023]]
    text = b'\n'.join(rows) + b'\n'
    if sha(text) != STATISTICS or any(lines.count(line) != 1 for line in rows):
        raise ValueError('Changed recognizer statistics')
    return text


def execution_audit(base, outputs):
    raw = outputs['tmp-recog.c']
    if sha(raw) != RAW[FILE]:
        raise ValueError('Unexpected raw recognizer output')
    projected, report = project(base, raw)
    helper = joins.elf_record('project', outputs['project'], 2, ['main'], [])
    result = rtl.execution_audit(outputs, CANONICAL, statistics(base))
    result['statistics_sha256'] = sha(outputs['run.log'])
    exact = outputs[FILE] == projected
    result.update(probe_passed=result['probe_passed'] and helper['passed'] and exact,
                  adapter=helper, raw=RAW, joins=report, projection_verified=exact)
    return result
