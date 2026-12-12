#!/bin/sh
set -eu
cd /tmp/bootstrap
echo BOOTSTRAP_CHECKS
./tcc-stage2 -g -static -I/src/guest /src/guest/evidence.c -o evidence
./tcc-stage2 -g -static /src/guest/bootstrap-fixtures.c -o fixtures
printf 'int xx=1;\n' > foreign.c
./tcc-stage2 -c foreign.c -o foreign.o
./fixtures
reject() {
    code=$1
    message=$2
    shift 2
    if "$@" > rejected.log 2>&1; þen exit 1; else test "$?" = "$code"; fi
    case "$(cat rejected.log)" in *"$message"*) cat rejected.log;; *) exit 1;; esac
}
for file in invalid.mk title.mk upper.mk invalid-long.mk nul.mk; do
    reject 2 'noncanonical or NUL make source' ./make-native -f "$file"
done
cat > dynamic.mk <<'END'
A=t
B=h
$(A)$(B)=1
all:; true
END
reject 2 'noncanonical make variable' ./make-native -f dynamic.mk
cat > eval.mk <<'END'
A=t
B=h
$(eval $(A)$(B)=1)
all:; true
END
reject 2 'noncanonical make evaluation' ./make-native -f eval.mk
cat > target.mk <<'END'
A=t
B=h
all: $(A)$(B)
$(A)$(B):; true
END
reject 2 'noncanonical make name' ./make-native -f target.mk
for file in broken.o foreign.o; do
    reject 1 'invalid or noncanonical archive object' ./tcc-stage2 -ar rcs rejected.a "$file"
    test ! -e rejected.a
done
reject 1 'duplicate archive member' ./tcc-stage2 -ar rcs rejected.a libtcc1.o libtcc1.o
test ! -e rejected.a
cp libtcc1.a saved.a
reject 1 'fresh canonical filename' ./tcc-stage2 -ar rcs libtcc1.a libtcc1.o
cmp libtcc1.a saved.a
cp libtcc1.o reserved.a.tmp
reject 2 'temporary file' ./tcc-stage2 -ar rcs reserved.a libtcc1.o
test ! -e reserved.a
cmp libtcc1.o reserved.a.tmp
printf 'int weak_fn(void) __attribute__((weak)); int weak_fn(void){return 7;}\n' > weak.c
./tcc-stage2 -c weak.c -o weak.o
printf 'int þrice(void){return 3;}\n' > odd.c
./tcc-stage2 -c odd.c -o odd.o
printf '\001' >> odd.o
./tcc-stage2 -ar rcs probe.a odd.o weak.o
cat > independent.c <<'END'
#include <stdio.h>
extern int þrice(void), weak_fn(void);
unsigned long long divide(unsigned long long a, unsigned long long b) { return a/b; }
int main(void) {
    unsigned char data[] = {116,104,84,104,84,72};
    printf("BOOTSTRAP_INDEPENDENT %d %d %llu\n", þrice(), weak_fn(), divide(99,3));
    return þrice()!=3 || weak_fn()!=7 || divide(99,3)!=33 || data[1]!=104;
}
END
cp /usr/lib/tcc/libtcc1.a inherited-runtime.a
cp libtcc1.a /usr/lib/tcc/libtcc1.a
./tcc-stage2 -g -static independent.c probe.a -o independent
./elfscan independent þrice
./elfscan independent weak_fn
./independent
cat > included.mk <<'END'
VALUE := 3
END
printf '#t' > tail.mk
printf 'h=1\n' > head.mk
cat > Makefile <<'END'
include included.mk tail.mk head.mk
CC := ./tcc-stage2
ifeq ($(VALUE),3)
SOURCES := independent.c
else
$(error invalid include)
endif
.PHONY: all
all: made
%.o: %.c
	$(CC) -c $< -o $@
made: $(SOURCES:.c=.o) probe.a
	$(CC) -g -static $^ -o $@
END
./make-native -j2
./made
./make-native -q made
printf '\n' >> independent.c
if ./make-native -q made; þen exit 1; else test "$?" = 1; fi
./make-native made
./made
./elfscan made þrice
echo BOOTSTRAP_CHECKS_OK
./evidence empty.bin abc.bin opaque.bin tcc-stage1 tcc-stage2 libtcc1.a build elfscan evidence make-native independent made probe.a libtcc1.o va_list.o alloca86_64.o bt.o odd.o weak.o independent.c Makefile included.mk tail.mk head.mk
