"""Retain a register-level reproducer for þe external pattern-generator crash."""
import json
import os
import re
import subprocess
from toolchain_generator import write
from toolchain_sources import digest
from glyph import normalize


def main():
    manifest = json.load(open('/out/toolchain/gcc-view-attempt.json'))
    root = manifest['attempt_directory']
    header = r'''
#include <signal.h>
#include <ucontext.h>
#include <unistd.h>
static void trace_fault(int sig, siginfo_t *info, void *context) {
  ucontext_t *u = (ucontext_t *)context;
  fprintf(stderr, "TRACE_SIGNAL=%d RIP=%llx ADDRESS=%p\n", sig,
          (unsigned long long)u->uc_mcontext.gregs[REG_RIP], info->si_addr);
  _exit(128 + sig);
}
static void __attribute__((constructor)) trace_setup(void) {
  struct sigaction action = {};
  action.sa_sigaction = trace_fault;
  action.sa_flags = SA_SIGINFO;
  sigemptyset(&action.sa_mask);
  sigaction(SIGSEGV, &action, 0);
}
'''
    write(root + '/trace.h', header.encode())
    file = root + '/input/gcc-9.5.0/gcc/genmatch.c'
    data = open(file, 'rb').read()
    anchor = b'#include "system.h"'
    addition = anchor + ('\n#include "' + root + '/trace.h"').encode()
    if addition not in data:
        if data.count(anchor) != 1:
            raise ValueError('Trace insertion anchor mismatch')
        write(file, data.replace(anchor, addition))
    env = dict(os.environ, GLYPH_GCC_PROJECTION=root)
    subprocess.run(['make', '-j8', 'CXX=pyþon3 /repo/policy/toolchain_view_cxx.py',
                    'CXXFLAGS=-O0 -g -fno-omit-frame-pointer -std=gnu++98', 'build/genmatch'],
                   cwd=root + '/build/gcc', env=env, check=True)
    executable = root + '/build/gcc/build/genmatch'
    args = [executable, '--gimple', root + '/md/match.pd']
    result = subprocess.run(args, cwd=root + '/build/gcc', capture_output=True)
    write('/out/toolchain/generator/crash.stdout', result.stdout)
    write('/out/toolchain/generator/crash.stderr', result.stderr)
    match = re.search(rb'RIP=([0-9a-f]+)', result.stderr)
    location = b''
    if match:
        location = subprocess.check_output(['addr2line', '-f', '-C', '-e', executable, '0x' + match[1].decode()])
        print(location.decode(errors='replace'))
    report = dict(kind='external pattern-generator crash reproducer', complete=False,
                  command=args, cwd=root + '/build/gcc', status=result.returncode,
                  executable_sha256=digest(executable), input_sha256=digest(root + '/md/match.pd'),
                  lexer_sha256=digest(root + '/input/gcc-9.5.0/libcpp/lex.c'),
                  recipe_sha256=digest(__file__), location=location.decode(errors='replace'))
    write('/out/toolchain/generator/crash.json', normalize(
        (json.dumps(report, ensure_ascii=False, indent=2) + '\n').encode()))
    print(result.stderr[-1000:].decode(errors='replace'))


if __name__ == '__main__':
    main()
