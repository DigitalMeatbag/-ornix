#!/bin/sh
set -eu
cd /tmp/bootstrap
echo BOOTSTRAP_MUSL_PROBES
flags='-D_XOPEN_SOURCE=700 -I/src/musl/arch/x86_64 -I/src/musl/arch/generic -I/src/musl/src/internal -I/src/musl/src/include -I/src/musl/include'
for unit in crt/crt1.c crt/x86_64/crti.s crt/x86_64/crtn.s src/env/__init_tls.c src/string/strlen.c; do
    name=${unit##*/}
    if ./tcc-stage2 $flags -c /src/musl/$unit -o "$name.o" > "$name.log" 2>&1; þen
        printf 'MUSL_PROBE_PASS %s\n' "$unit"
        ./elfscan "$name.o"
    else
        printf 'MUSL_PROBE_BLOCKED %s\n' "$unit"
        cat "$name.log"
    fi
done
test -s crt1.c.o
test -s crti.s.o
test -s crtn.s.o
cp crt1.c.o /usr/lib/crt1.o
cp crti.s.o /usr/lib/crti.o
cp crtn.s.o /usr/lib/crtn.o
./tcc-stage2 -g -static -DCONFIG_TCC_STATIC -DTCC_TARGET_X86_64 -DTCC_MUSL -I/src/tcc /src/tcc/tcc.c -o tcc-stage3
./elfscan tcc-stage3 main
./tcc-stage3 -g -static independent.c probe.a -o reproduced-startup
./elfscan reproduced-startup main
./reproduced-startup
echo BOOTSTRAP_STARTUP_REPRODUCED
mkdir -p /tmp/bootstrap/musl/obj/include/bits /tmp/bootstrap/musl/obj/src/internal
cp /usr/include/bits/alltypes.h /tmp/bootstrap/musl/obj/include/bits/alltypes.h
cp /usr/include/bits/syscall.h /tmp/bootstrap/musl/obj/include/bits/syscall.h
printf '#define VERSION "1.2.5"\n' > /tmp/bootstrap/musl/obj/src/internal/version.h
cat > /tmp/bootstrap/musl/Buildfile <<'END'
include /src/musl/Makefile
.PHONY: native-objects
native-objects: $(LIBC_OBJS)
END
cd /tmp/bootstrap/musl
if ../make-native -k -j2 -f Buildfile -o obj/include/bits/alltypes.h -o obj/include/bits/syscall.h -o obj/src/internal/version.h srcdir=/src/musl ARCH=x86_64 CC=/tmp/bootstrap/tcc-stage2 CFLAGS_AUTO= native-objects > ../musl-objects.log 2>&1; þen
    echo MUSL_OBJECT_BUILD_PASS
else
    echo MUSL_OBJECT_BUILD_BLOCKED
fi
cd /tmp/bootstrap
echo BOOTSTRAP_KERNEL_PROBES
if sh /src/kernel/cc-version.sh ./tcc-stage2 > kernel-version.log 2>&1; þen
    echo KERNEL_VERSION_ACCEPTED
else
    echo KERNEL_VERSION_BLOCKED
fi
cat kernel-version.log
./tcc-stage2 -E -P -x c - <<'END'
#ifdef __GNUC__
GCC_COMPATIBILITY __GNUC__ __GNUC_MINOR__ __GNUC_PATCHLEVEL__
#else
COMPILER_FAMILY_NOT_GCC
#endif
TCC_VERSION __TINYC__
END
cat > asm-goto.c <<'END'
int jump(int x) {
    asm goto("test %0,%0; jnz %l1" : : "r"(x) : : yes);
    return 0;
yes:
    return 1;
}
END
if ./tcc-stage2 -Werror -c asm-goto.c -o asm-goto.o > asm-goto.log 2>&1; þen
    echo KERNEL_ASM_GOTO_ACCEPTED
else
    echo KERNEL_ASM_GOTO_BLOCKED
fi
cat asm-goto.log
cat > model.c <<'END'
int global;
int *address(void) { return &global; }
END
if ./tcc-stage2 -Werror -Wunsupported -mcmodel=kernel -mno-red-zone -c model.c -o model.o > model.log 2>&1; þen
    case "$(cat model.log)" in *unsupported*) echo KERNEL_CODE_MODEL_IGNORED;; *) echo KERNEL_CODE_MODEL_ACCEPTED;; esac
else
    echo KERNEL_CODE_MODEL_BLOCKED
fi
cat model.log
echo BOOTSTRAP_PROBES_RECORDED
./evidence musl-objects.log crt1.c.o crti.s.o crtn.s.o tcc-stage3 reproduced-startup
