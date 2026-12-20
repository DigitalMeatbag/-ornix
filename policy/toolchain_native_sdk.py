"""Bind SDK header generated using privately replayed configuration."""
from toolchain_consume import manifest
from toolchain_cxxconfig import verify
from toolchain_as import load
from toolchain_sdkconfig_inputs import AUDIT as CONFIG_AUDIT
RUN='cxxconfig-173-60'
AUDIT='4835257a8c3aa3448d3bb79f62cf0ed230394a168887b917f1a993810ef19656'


def add_native_sdk(base,native):
    stored=manifest(base+'/'+RUN,'guest/cxxconfig-audit.json',AUDIT)
    actual,outputs=verify(base,base+'/'+RUN,173)
    source=load(base+'/'+RUN+'/inputs/projections.json')
    if stored!=actual or not actual['cxxconfig_passed'] or source['cxxconfig']['native_config']['audit']!=CONFIG_AUDIT:
        raise ValueError('Unverified native SDK chain')
    key='stage/usr/include/c++/9.5.0/x86_64-pc-linux-musl/bits/c++config.h'
    if key in native:raise ValueError('Conflicting SDK header')
    native[key]=dict(name='c++config.h',data=outputs['c++config.h'],artifact=RUN+'/guest/artifacts/c++config.h',original=source['cxxconfig']['expected'])
