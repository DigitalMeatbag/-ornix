"""Bind private native c++config.h while retaining prior native products."""
from toolchain_consume import manifest
from toolchain_cxxconfig import verify,plan
RUN='cxxconfig-170-57'
AUDIT='8307a6dcc3ed32571965bffd8fedd703ebaf361b33f6e51972103ac6a6626730'


def add_cxxconfig(base,native):
    stored=manifest(base+'/'+RUN,'guest/cxxconfig-audit.json',AUDIT)
    report,outputs=verify(base,base+'/'+RUN,170)
    source,files,raw=plan(base,170)
    if stored!=report or not report['cxxconfig_passed']:raise ValueError('Unverified SDK header')
    key='stage/usr/include/c++/9.5.0/x86_64-pc-linux-musl/bits/c++config.h'
    if key in native:raise ValueError('Conflicting SDK input')
    native[key]=dict(name='c++config.h',artifact=RUN+'/guest/artifacts/c++config.h',data=outputs['c++config.h'],original=source['cxxconfig']['expected'])
