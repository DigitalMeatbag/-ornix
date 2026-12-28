"""Bind private machine outputs to recorded frontend projections."""
from toolchain_as import digest
from toolchain_cc1 import session
from toolchain_consume import manifest, pinned
from toolchain_md import OUTPUT_HASHES, audit_execution, plan
from toolchain_preprocess import check_image

INDEX = 'bead797d4206610ca84e6f6af768ec4ed9c2e6c5e8c569cc4d5e06fdbbf4a612'
RUN = 'machine-214-76'
HEADER = '7ef30cea5c9e221a86a56b25302057953f4ca5a450babe246127dde7ffc6da07'
PRODUCTS = {'host/insn-constants.h': HEADER, 'build/gcc/insn-enums.c': OUTPUT_HASHES['insn-enums.c']}
UNITS = {'f121.ii', 'f347.ii', 'f211.ii', 'f191.ii', 'f467.ii', 'f280.ii'}


def add_machine(base, native):
    pins = manifest(base, 'continuation-50.json', INDEX)['sha256']
    run = base + '/' + RUN
    key = RUN + '/guest/machine-audit.json'
    report = manifest(base, key, pins[key])
    actual, outputs = session(base, run)
    expected, files = plan(base, 214)
    if actual != expected:
        raise ValueError('Changed machine execution recipe')
    check_image(run, actual, files)
    fresh = audit_execution(outputs)
    if (not fresh['probe_passed'] or report != dict(fresh, accepted=False, tools_installed=False,
            session_sha256=digest(run + '/guest/acceptance.json'))):
        raise ValueError('Changed private machine execution')
    for name, original in PRODUCTS.items():
        product = name.rsplit('/', 1)[1]
        key = RUN + '/guest/artifacts/' + product
        data = pinned(base + '/' + key, pins[key])
        if name in native or outputs[product] != data:
            raise ValueError('Conflicting machine output')
        native[name] = dict(name=product, original=original, artifact=key, data=data)


def check_machine(selection):
    used = selection['used']
    common = {'auto-host.h', 'config.h', 'gmp.h', 'c++config.h'}
    if (selection['batch'] != 26 or set(used) != UNITS or
            any(not common.issubset(names) for names in used.values())):
        raise ValueError('Changed machine consumer selection')
    for name in PRODUCTS:
        product = name.rsplit('/', 1)[1]
        if {k for k, names in used.items() if product in names} != {'f211.ii'}:
            raise ValueError('Changed machine output consumer')
