"""Bind gstdint while preserving independently proven compiler banners."""
from toolchain_stdint import verify,plan
from toolchain_consume import manifest
from glyph import normalize
RUN='stdint-168-55'
AUDIT='76977fc62d2d92e203de2969cb150a359aa2e81cabbf1800b3d99cf25fca4d20'


def add_stdint(base,native):
    stored=manifest(base+'/'+RUN,'guest/stdint-audit.json',AUDIT)
    report,outputs=verify(base,base+'/'+RUN,168)
    source,files,raw=plan(base,168)
    if stored!=report or not report['stdint_passed'] or not report['banner_verified'] or not report['body_equal']:
        raise ValueError('Unverified stdint generation')
    native['build/gcc/../libdecnumber/gstdint.h']=dict(name='gstdint.h',artifact=RUN+'/guest/artifacts/gstdint.h',
        data=outputs['gstdint.h'],original=source['stdint']['raw'],
        banner_reference=normalize(raw),banner_audit=AUDIT)
