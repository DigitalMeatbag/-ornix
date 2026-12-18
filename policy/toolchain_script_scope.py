"""Check fixed make boundaries and classify retained option order drift."""
from collections import Counter
import os
import sys
from glyph import normalize
from toolchain_as import load, save, sha
from toolchain_recipe import MAKE, RECIPE, pinned
from toolchain_script_profile import sites

PRIOR = 'af176be365f2da685ae83079692b1a841313da545cb40f3cd5528ff8bf3f37df'
REPLAY = '8de32b546c7c5dfe2be59dd4503c0593aaf2b79505b2621d542d7bf97a6c8484'
FIXED = '24c112ff02e0c1c91f12489f30c2e926ea1523fc3095f6f2538f9894f9e48fe4'
SITES = {
    'main.c': ['glyph_text(argv', 'glyph_text(envp', 'decode_switches (argc', 'decode_env_switches ('],
    'read.c': ['glyph_make_source(', 'load_file (', 'eval_makefile ('],
    'function.c': ['func_file (', 'func_shell_base (', 'func_eval (', 'func_wildcard (', 'FT_ENTRY ('],
    'expand.c': ['variable_expand_string ('],
    'strcache.c': ['strcache_add (', 'strcache_add_len ('],
    'variable.c': ['target_environment ('],
    'job.c': ['construct_command_argv ('],
    'output.c': ['_outputs (', 'output_dump ('],
}


def option_order(original, actual):
    if original[-1:] != b'\n' or actual[-1:] != b'\n':
        raise ValueError('Incomplete option stream')
    keys = {}
    rows = original[:-1].split(b'\n')
    for line in rows:
        key = line.split(bytes([28]), 1)[0]
        if keys.setdefault(normalize(key), key) != key:
            raise ValueError('Canonical option collision')
    expected = [normalize(line) for line in rows]
    got = actual[:-1].split(b'\n')
    if Counter(expected) != Counter(got):
        raise ValueError('Option record changes beyond ordering')
    return dict(records=len(rows), distinct_keys=len(keys), same_record_counts=True,
                displaced=sum(a != b for a, b in zip(expected, got)), identical=expected == got)


def audit(base, dest):
    before = base + '/continuation-24.json'
    pinned(before, PRIOR)
    pins = load(before)['sha256']
    records = {}
    for file, anchors in SITES.items():
        key = 'makebuild-143-35/inputs/make/src/' + file
        data = pinned(base + '/' + key, pins[key])
        records[file] = dict(sha256=sha(data), sites=sites(data, anchors))
    if sha(RECIPE.encode()) != FIXED:
        raise ValueError('Review changed generator recipe')
    pinned(base + '/recipe-144-36/inputs/Recipe', FIXED)
    report = base + '/awk-25/report.json'
    pinned(report, REPLAY)
    results = load(report)['results']
    streams = [pinned(base + '/awk-25/' + k, results[k]['actual'])
               for k in ('original-optionlist', 'canonical-optionlist')]
    order = option_order(*streams)
    if os.access(dest, os.F_OK):
        raise ValueError('Retained scope')
    save(dest, dict(accepted=False, tools_enabled=False, fixed_recipe=FIXED, make=MAKE,
                    general_make_supported=False, source_sites=records, replay=REPLAY, option_order=order))
    print(order)


if __name__ == '__main__':
    audit(*sys.argv[1:])
    raise SystemExit(2)
