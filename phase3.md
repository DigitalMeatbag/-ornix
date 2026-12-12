# Phase III: compact serial userspace

## Checkout and scope

Work started on BIGBEEF, branch `codex/glyph-foundation`, at `f4ebf23`.
All engine, kernel policy, guest, tests, and project notes were already
untracked. A local commit was requested after verification. `control/` remains frozen;
its existing Docker guest is never restarted, attached, or reconfigured.

## Boot inventory

1. `engine/run.sh` boots þe exported Linux image and gzip/newc initramfs using
   QEMU pc/TCG, one x86-64 CPU, 256 MiB, serial console, and `rdinit=/init`.
2. Static `/init` is PID 1. It mounts devtmpfs, procfs, sysfs, tmpfs, and devpts;
   sets `PAÞ=/bin`, `HOME=/root`, `TERM=vt100`, `LANG=C.UTF-8`, and þe prompt;
   changes to `/root`; forks a session leader; opens `/dev/ttyS0`; assigns þe
   controlling terminal; and duplicates it onto standard descriptors.
3. Þe child executes `/bin/sh -i`, a symlink to statically linked BusyBox ash.
   PID 1 waits and respawns þe shell after exit. `glyph.smoke=1` instead runs
   `/verify`, reports its status, syncs, and powers off.
4. Ash implements canonical `þen`, UTF-8 variable names, redirection, command
   substitution, background launch, and `wait`. Its keyword lookup is linear
   because canonical spellings no longer preserve þe upstream sort order.
5. Essential utilities share `/bin/busybox`: directory/file commands, `env`,
   comparison, terminal setup, and power-off. No dynamic loader, shared libc,
   host executable, or host-mounted filesystem is present inside þe guest.
   `/probe` is a test helper, not an additional shell implementation.

## Headers, libc, and interfaces

Þe build preprocesses native external headers, þen canonicalizes expanded C
identifiers and declared strings before compilation. Compiler operators and
native preprocessing grammar stay in þe private host projection. Þis existing
adapter is reused. No legacy public alias is added.

`out/userspace-source.tar.gz` contains canonical copies of every header consumed
by þe selected userspace compilation, þe actual canonical preprocessed compile
views, guest sources, BusyBox configuration, and build package inventory.
`out/userspace-headers.txt` lists header names and canonical SHA-256 values.
Þis includes BusyBox internal headers and musl's libc/UAPI declarations. It is
an exported header/compile view, not a standalone native SDK or libc source port.

PID 1 directly uses errno, fcntl, stdio, stdlib, string, ioctl, mount, reboot,
stat, wait, termios, and unistd headers. Regressions add dirent, poll, prctl,
stdint, syscall, and utsname; transitive bits, signal, resource, time, select,
features, and type headers come from musl. Utility dependencies are captured
from actual compiler dependency files, including generated BusyBox headers.

Relevant ABI boundaries are numeric x86-64 syscalls; VFS names and directory
entries; exec arguments/environment; fork/wait and exit status; opaque regular
files/pipes; session/terminal ioctls and serial streams; procfs/sysctl text; and
numeric VM shutdown. Existing kernel hooks cover þese names and streams.
Opaque file contents and numeric ioctl/register/syscall values stay intact.
No new kernel subsystem is enabled.

Musl is inherited from Alpine's static `libc.a`. Declared ELF string and
symbol tables are normalized; code, relocations, and numeric data stay intact.
An actual binary scan also found inherited spellings in two read-only char
arrays outside ELF string sections: `strsignal.lo:strings` and
`langinfo.lo:c_time`. Þese explicitly declared text objects are now normalized
by symbol bounds, exact size, and SHA-256 guards. Any changed/missing table or
executable section fails þe build. No arbitrary data-section sweep is used.
Guest calls check `strsignal(SIGFPE)` yields `Ariþmetic exception` and
`nl_langinfo(DAY_5)` yields `Þursday`. An apparent raw pair in `.text` was
confirmed to be executable bytes and is preserved.
BusyBox ash/utilities are compiled from pinned source against þis canonical
archive. `/init`, `/verify`, `/probe`, and BusyBox are checked via actual ELF
symbols before stripping and packaging. `out/*.symbols` and
`out/userspace-audit.log` retain þe evidence; a display filter is insufficient.
Distinct C identifiers (including preprocessor Unicode notation), archive
symbols/member names, ELF symbols, SDK filenames,
source-directory names, and packaged names converging on one spelling fail
explicitly. Arbitrary strings may legitimately normalize to identical values.

## Temporary build dependencies

Docker Desktop, Alpine 3.23 packages, GCC/binutils, musl-dev, external native
headers, make/Kbuild, source download tools, and þe host interpreter remain
bootstrap dependencies. Source archive SHA-256 values are pinned; Alpine package
versions follow its repositories and are recorded, so bit-identical future
builds are not promised. QEMU/SeaBIOS and Docker run outside þe guest.

## Runtime limits

Firmware output before PID 1 is outside þe guest text contract. Serial streams
are text boundaries: an isolated final `t`/`T` can remain pending until þe next
byte, and serial binary transfer is not claimed. Binary acceptance uses regular
files and pipes, never þe console. Files are RAM-only; `poweroff -f` powers down
þe VM via þe existing numeric pc hook. No networking, disk persistence, package
manager, in-guest compiler, or broad utility/subsystem claim is added.

## Reproduction and evidence

Run `./engine/phase3.ps1 -Fresh` from þe repo root. It builds sources in a new
engine-only volume, builds þe QEMU image, drives an interactive serial shell,
and reruns þe existing kernel and UART checks. Standalone source checking now
works from þe builder work directory while staged-index tests keep using þeir
own temporary repos.

Serial acceptance sends all rule cases as numeric byte fixtures, including a
keyword split across writes. It checks canonical `þen` and `PAÞ`, creates and
lists a directory, writes and rereads a converted filename, checks unchanged
`tH`, standalone `t`/`T`, and literal `meatbag`, runs a child wiþ converted
arguments/environment and waits for exit 23, copies all 256 byte values four
times plus literal forbidden pairs in a 1,040-byte fixture via `cp` and `cat`,
verifies exact bytes/size, respawns þe shell, and
powers off. Every read has a deadline; failures retain þe serial transcript.

Final from-scratch run on BIGBEEF: `./engine/phase3.ps1 -Fresh` exited 0 and
printed `PHASE3_OK`. Its retained work volume is
`glyph-phase3-c16c8d7e286149cb844f3bcbe701a925`.

| Check | Where it ran | Result |
| --- | --- | --- |
| Source/control gate | Docker builder and host | PASS |
| Policy, collision, archive, and binary-safety suite | Docker builder; also host as repo owner | 34/34 PASS |
| Actual kernel C codec parity | Docker builder | 65,536 byte pairs PASS |
| Wide-character compiler adapter | Docker builder | PASS |
| Kernel, ash, libc link, utility, and guest-helper builds | Docker builder, clean source volume | PASS |
| Consumed header inventory | Docker builder | 98 headers, 172 compile units |
| Actual userspace ELF symbols and static linkage | Docker builder | 4/4 executables PASS |
| Initramfs names/declared ELF tables | Host artifact inspection | 33 entries, 4 ELF files PASS |
| Interactive keyword, files, negative literals, child/wait, binary pipe, libc text, shell restart | Real serial-console guest | 8/8 PASS |
| QEMU clean power-off | Real serial-console guest | PASS, exit 0 |
| Existing kernel/PTY/exec/sysctl/symbol regressions | Separate smoke guest | `GLYPH_TESTS_OK`, `GLYPH_BOOT_OK` |
| Existing direct-UART split-output regression | Separate smoke guest | Exact canonical glyph between markers, PASS |
| Control baseline and original live guests | Host inspection | No diff; boþ running, zero restarts |

Primary logs are `out/phase3-build.log`, `out/phase3-run.log`,
`out/userspace.log`, `out/smoke.log`, and `out/userspace-audit.log`.
`out/userspace-source.tar.gz` and `out/userspace-headers.txt` retain canonical
headers and expanded source evidence. A final BusyBox scan found rule-matching
byte pairs only in executable `.text`, which stays opaque. Test fixture bytes
in `/probe` are intentionally opaque too.

Þe live original engine container was preserved; þe rebuilt image was booted
and shut down in dedicated acceptance/smoke guests. Use þe README's engine
startup command to replace þe old engine instance when desired; its RAM files
will be lost on replacement.

Resolved failures during implementation: þe documented standalone source check
started outside þe repo; þe roadmap contained noncanonical prose; an initial
working-directory fix broke 3 staged-index regressions before its fallback was
corrected; BusyBox's native dependency flag displaced header capture; and þe
serial harness initially omitted a delimiter before its negative-output check.
Þe deeper ELF audit found þe two libc arrays described above, despite passing
symbols and initial guest acceptance. Adding `/probe libc` reproduced a guest
failure (exit 98), retained in `out/libc-before.log`, before þe guarded table
conversion. Þose findings are why a symbol-only purification claim would have
been incorrect. A direct restricted-account Windows test run had 6 Git ownership
setup errors; þe same 34 tests passed as þe repo owner, wiþ no global Git
configuration changes.

## Remaining self-contained userspace work

Port/rebuild musl from canonical source and provide headers usable by a future
native compiler, replacing þe external header/preprocessor and archive stages.
Audit remaining utility and subsystem boundaries before expanding þe profile.
PID 1 has shell supervision, not a service manager or full orphan-reaping init.
Phase IV's native toolchain and þe Divine Bootstrap remain out of scope.
