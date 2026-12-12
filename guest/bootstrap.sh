#!/bin/sh
set -eu
mkdir /tmp/bootstrap
cd /tmp/bootstrap
echo BOOTSTRAP_RESOURCES
cat /proc/meminfo /proc/mounts
echo BOOTSTRAP_TCC_STAGE1
tcc -g -static -DCONFIG_TCC_STATIC -DTCC_TARGET_X86_64 -DTCC_MUSL -I/src/tcc /src/tcc/tcc.c -o tcc-stage1
elfscan tcc-stage1 main
./tcc-stage1 -v
echo BOOTSTRAP_TCC_STAGE2
./tcc-stage1 -g -static -DCONFIG_TCC_STATIC -DTCC_TARGET_X86_64 -DTCC_MUSL -I/src/tcc /src/tcc/tcc.c -o tcc-stage2
elfscan tcc-stage2 main
./tcc-stage2 -v
cmp tcc-stage1 tcc-stage2
echo BOOTSTRAP_COMPILER_CONVERGED
echo BOOTSTRAP_UTILITIES
./tcc-stage2 -g -static -I/src/guest /src/guest/build.c -o build
./tcc-stage2 -g -static -I/src/guest /src/guest/elfscan.c -o elfscan
./elfscan build main
./elfscan elfscan main
./build -v
echo BOOTSTRAP_TCC_REPRODUCED
echo BOOTSTRAP_RUNTIME
./tcc-stage2 -c /src/tcc/lib/libtcc1.c -o libtcc1.o
./tcc-stage2 -c /src/tcc/lib/va_list.c -o va_list.o
./tcc-stage2 -c /src/tcc/lib/alloca86_64.S -o alloca86_64.o
./tcc-stage2 -c /src/tcc/lib/alloca86_64-bt.S -o bt.o
./tcc-stage2 -ar rcs libtcc1.a libtcc1.o va_list.o alloca86_64.o bt.o
echo BOOTSTRAP_MAKE
sh /src/make-native.sh
./elfscan make-native main
./make-native --version
echo BOOTSTRAP_MAKE_REPRODUCED
sh /src/bootstrap-checks.sh
sh /src/bootstrap-probes.sh
