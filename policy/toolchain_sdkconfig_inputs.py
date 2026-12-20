"""Bind verified private SDK configuration as a generation input."""
from toolchain_sdkconfig import verify
from toolchain_consume import manifest
RUN='sdkconfig-172-59'
AUDIT='9304a0b62e54b2df8896aab9ef1435434cd5283d373ec1a18d81794a5650edaf'


def config_input(base):
    stored=manifest(base+'/'+RUN,'guest/sdkconfig-audit.json',AUDIT)
    report,outputs=verify(base,base+'/'+RUN,172)
    if stored!=report or not report['sdkconfig_passed']:raise ValueError('Changed native SDK configuration')
    return outputs['config.h'],dict(run=RUN,audit=AUDIT,session=report['session_sha256'])
