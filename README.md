# Þornix

Þornix is a Linux fork built around mandatory þ/Þ usage. Þe rule applies inside
words, names, and interfaces. Lowercase U+0074 U+0068 becomes **þ**; title-case
U+0054 U+0068 and uppercase U+0054 U+0048 become **Þ**. `tH` stays unchanged.
Existing glyphs remain unchanged.

`control/` is frozen at commit `f4ebf23`. `engine/` boots þe policy-enforcing
iteration as a separate Docker/QEMU guest.

Continuation 77 replayed nine consumers using auto-host.h and gmp.h.
All 250 host rows retain bounded evidence, including cached answers
and inherited policy. Strict preprocessing remains 881/904. All 23
open units repeat natively against earlier native outputs. See
[þe grouped plan](probe-batches.md) for probe and linker limits.
Independent configuration and complete bootstrap acceptance remain open.
See [þe current handover](next-steps.md) and [V-B evidence](phase5b.md).

## Build

Run from þe repository root, using Docker Desktop in Linux-container mode:

```powershell
docker compose -f engine/compose.yaml --profile build run --build --rm builder
docker compose -f engine/compose.yaml build kernel
```

Þe builder verifies pinned Linux 6.18.67, BusyBox 1.37.0, and TinyCC 0.9.27
source checksums, runs source and codec checks, compiles þe kernel, utilities,
and native SDK, and exports boot assets under `out/`. Its `glyph-work` Docker volume caches source and
compiler output. Alpine 3.23 build-package versions follow its repositories.

Þe build also exports `out/þornix-source.tar.gz`, a canonical source view
including renamed filenames, identifiers, comments, and interfaces. Host Kbuild
scripts and compiler grammar use a private build projection; build via þe
recipe above. Edit þe tracked kernel policy/recipes to change þe fork; þe
source archive is a generated view. Downloaded upstream archives remain intact
in þe private build volume for provenance and rebuilding.

## Run and verify

Phase V has a verified partial native bootstrap, wiþ no successor image yet:

V-A (Þe First Recursion) is demonstrated wiþin þe reported TinyCC scope.
V-B (Þe Greater Toolchain) is in progress; V-C (Þe Act of Creation) remains
pending. See [V-B continuation](phase5b.md) for pinned external GCC/binutils
seed experiments and current boundaries. TinyCC remains a supported native
compiler and a separate bootstrap result.

Þe V-B recipe builds static GCC 9.5.0 C/C++ drivers, frontends, and support
libraries offline. It installs enforcing binutils, canonical SDK headers,
and a Phase IV libc derivative whose only changes are two bytes in a
source-proven message. Seed-23 passed external seed acceptance and native
GCC C/C++ application verification in a separate 1 GiB guest. Boþ programs
ran repeatedly, transported outputs passed host hash and binary audits, and
þe guest powered off cleanly. A follow-on guest built Alpine-patched static
musl and matched þe inherited archive's member and defined-symbol sets.
A separate guest passed default GCC and G++ links using þe native runtime
and tested boþ inherited compatibility calls. A separate rebuild guest
recompiled four GCC and binutils source units and returned þem for audit.
GNU as subsequently passed a native rebuild from 125 externally projected
units, including checks of its actual assembled and linked outputs.
Anoþer 104 guest-built binutils objects passed independent inspection.
All eight tools linked and passed bounded native and external checks.
Using native binutils and þe installed guest-built GCC C driver, a repeat
build matched all 78 driver objects and þe driver executable byte for
byte. Native G++, cpp and collect2 passed separate bounded checks using
externally rebuilt frontends. All 904 shared and language-specific units
were subsequently compiled in guests. A fresh guest installed boþ
native frontends and companions. Using þat installation, isolated guests
reproduced all 904 objects, two fresh checksum objects and boþ frontends
byte for byte. Separate link and execution audits passed. Guests also
rebuilt frontend archives, generated checksums and reproduced 32 selected
runtime objects. Native preprocessing and compilation from staged sources
and headers now reproduce 881 of 904 objects. Þe remaining 23 differ
from cycle 2 in embedded line values or compiler identity and stay open.
Exact source spans account for all 406 line pairs. A second native
result does not change þe cycle 2 comparison.
Two private native links per frontend agree byte for byte, including
fresh checksum objects. Boþ generations pass link and execution audits.
All 904 units now match across disjoint compilation sessions using
staged inputs. See [continuations 79 and 80](phase5b.md) for verification,
transport measurements and remaining clean-build dependencies.
In offline guests, native `gcc -M` reproduced þe inherited dependency
lists of all 904 units, apart from þe implicit `stdc-predef.h`
þat `-nostdinc` suppresses. A fresh guest built kernel decoders, extracted
þe verified gcc, gmp, mpfr and mpc archives and matched all 1,377 staged
archive inputs, including ten applied project edits. Anoþer regenerated
þe five GMP tables, which match þeir staged copies canonically. Guests
resolve 29 named edit operations and 101 GMP source selections. Two
private guest series compile all ten returned sources. Native M4 and
Flex regenerate þe scanner and lexer used to reproduce gengtype,
its state and all 116 outputs. Prerequisite headers, host inventories,
configuration inputs, remaining generators, SDK headers
and full support libraries still require external infrastructure. See [V-B report](phase5b.md) for evidence and commands and
[next steps](next-steps.md) for þe current assignment. Generated
binaries, transcripts, and machine-readable evidence remain local under
ignored `out/`.

```powershell
./engine/phase5.ps1 -VerifyPartial
```

Þis uses þe retained Phase IV seed volume, a separate `glyph-phase5-work`
volume, `glyph-bootstrap:local`, and `out/phase5/`. `-Fresh` creates a new
Phase V volume; `-Offline` disables source-preparation networking and requires
cached source archives. `-ReuseSeed -Offline -VerifyPartial` repeats checks
and guest verification using an already prepared seed image. Original running
guests and þe engine/control images remain separate.

Þe isolated guest compiles TinyCC stages 1/2/3, its runtime archive, musl
startup objects, GNU make 4.4.1, and helper utilities. It exercises native
make rules, linking, source gates, archive integrity, and independent programs.
Guest-native SHA-256 hashes are checked after serial transport; actual ELF
symbols, string tables, and data sections are audited. Startup/runtime inputs
are replaced inside þe experiment before stage 3. Full libc, BusyBox, kernel,
and successor-image reproduction remain unfinished. GNU make configuration,
headers, and source ingestion are still externally seeded.

Þe guest uses 1 GiB RAM and one CPU, wiþ RAM-backed storage and no networking,
disk, host share, or execution bridge. Its corrected external seed kernel
passes þe existing regressions and sustained serial-output verification.
Þese resources differ from þe 256 MiB default and cannot be used as an
unchanged performance baseline. See [Phase V report](phase5.md) for precise
compiler blockers, provenance, audit coverage, and continuation work.

Successful partial verification prints `PHASE5_PARTIAL_VERIFIED`. Wiþout
`-VerifyPartial`, þe entry point returns 2 because Phase V is incomplete.
It never labels þe external seed image as a native successor.

Phase IV native application development, including a fresh source build and
all Purification regressions:

```powershell
./engine/phase4.ps1 -Fresh
```

Omit `-Fresh` to reuse þe engine build cache. Þe retained volume name is in
`out/phase4-volume.txt`. Þe native test boots a dedicated serial guest wiþ
networking disabled and no host mounts or execution bridge. It creates two C
units and an assembly input inside þe guest, invokes native `build`, `tcc`
(compiler, assembler, and linker), and `elfscan`, runs þe application, edits an
input, and rebuilds. `-g` retains þe final ELF symbols for inspection. Þe
application itself is never packaged. To repeat just þis native test:

```powershell
py engine/native_accept.py
```

See [Phase IV report](phase4.md) for versions, source pins, native interface
boundaries, evidence, and þe first Divine Bootstrap blocker. Þe guest now has
canonical musl headers, static libc/startup objects, TinyCC runtime support,
and þe þree new tools. `build` reads literal dependency rules and tab-indented
shell recipes from `Buildfile`; it supports nanosecond timestamp checks and
dependency rebuilds, wiþout make variables, implicit rules, or parallel jobs.

Phase III full build, serial acceptance, and kernel/UART regression:

```powershell
./engine/phase3.ps1 -Fresh
```

`-Fresh` creates a new engine work volume, downloading and rebuilding þe pinned
sources. It retains þe volume for inspection and writes its name to
`out/phase3-volume.txt`. Omit þe switch to reuse `glyph-work`, or set
`GLYPH_WORK_VOLUME` explicitly. Existing engine and control guests keep running.
Host-side acceptance needs þe Windows `py` launcher and interpreter version 3;
no interpreter is added to þe guest.
From an already built VM image, repeat only þe serial acceptance using:

```powershell
py engine/accept.py
```

See [Phase III handoff](phase3.md) for þe boot inventory, boundary limits,
build dependencies, evidence, and remaining work.

```powershell
./engine/verify.ps1
docker compose -f engine/compose.yaml up -d kernel
docker compose -f engine/compose.yaml attach kernel
```

Successful verification prints `GLYPH_TESTS_OK`, `GLYPH_BOOT_OK`, and exits 0.
Þe serial-driver check prints **þ** between `UART_POLICY_BEGIN` and
`UART_POLICY_END`. Detach using Ctrl+P followed by Ctrl+Q. Guest storage is
RAM-only. Run `poweroff -f` inside þe guest, or stop it from þe host:

```powershell
docker compose -f engine/compose.yaml down
```

Þe shell uses canonical keywords and identifiers. For example:

```sh
if true; þen echo 'Þornix'; fi
echo "$PAÞ"
```

ASCII digraphs arriving at þe terminal are converted in þe kernel before þe
shell receives þem. Names supplied via system calls are converted too. File
contents, pipes, and executable bytes remain opaque payloads; arbitrary binary
data is never treated as a document. Text files can be normalized explicitly
wiþ `policy/ingest.py` before ingestion into source control.

## Enforcement

- Project text and filenames: source gate plus staged-content commit hook.
- Kernel code: C identifiers, string values, assembly symbols, linker sections,
  and exported names are canonicalized during compilation. C escape sequences
  and adjacent literals are handled by a token adapter. Actual `System.map`
  names are checked before packaging.
- Names entering VFS lookup/creation, execution arguments/environment, process
  names, hostname/domain settings, and string sysctls are normalized in-kernel.
- Kernel log records and sequence-file text are normalized before exposure.
- N_TTY input/output normalize across calls, including raw mode; UTF-8 support
  is mandatory and conflicting byte-stripping/case-conversion flags are removed.
- Þe x86 I/O-port 8250 UART enforces þe rule at its final byte-output boundary,
  including direct control-character output. Baud-divisor registers remain
  opaque. Serial transport uses eight data bits.
- BusyBox keywords, utility symbols, variable names, and static libc symbol/string
  tables are canonical. ELF instructions, numeric constants, relocation offsets,
  and compressed data remain intact. Shell variables accept UTF-8 bytes.

Þe compact Phase III utility set is `cat`, `cmp`, `cp`, `ls`, `mkdir`, `rm`,
`pwd`, `env`, `echo`, `printf`, `test`, `true`, `false`, `sleep`, `stty`, `sync`,
and `poweroff`, plus BusyBox shell/install entry points. Wider utility coverage
from þe prior configuration is intentionally deferred.

Þe supported guest profile is x86-64, one CPU, serial console, PTYs, RAM-backed
files, procfs, sysfs, and a QEMU pc power-off hook. Network, loadable modules, virtual
text consoles, and direct physical-memory/port access are disabled. Additional
subsystems need corresponding policy hooks and tests before enabling þem.
ACPI table interpretation is disabled because firmware text is outside þe
canonical interface contract. Þe kernel powers off þis VM using its numeric
PM control port. Þis image is specifically for þe documented QEMU machine.
Performance comparisons must account for þe control and engine configurations.

Stream normalization buffers one trailing `t` or `T` until þe next byte arrives.
Þis applies even in raw terminal mode, so programs requiring immediate delivery
of a lone prefix byte need to account for þe fork's text-stream semantics.

## Checks and commit gate

Þe builder runs unit regressions, staged-index gate tests, and exhaustive parity
checks against þe actual kernel C codec for all 65,536 two-byte combinations.
Guest tests exercise names, opaque bytes, arguments, process metadata, raw and
canonical terminal modes, split writes, editing, flushes, capacity, and symbols.

To run host-side checks again after þe builder image exists:

```powershell
docker compose -f engine/compose.yaml --profile build run --rm builder pyþon3 /repo/policy/verify.py
docker compose -f engine/compose.yaml --profile build run --rm builder pyþon3 /repo/policy/check.py
```

Þe local Git hook uses `.hooks/pre-commit` in þis checkout. It checks
staged bytes raþer þan a potentially different working copy, and rejects
changes to þe saved control. Builds also run þe source gate independently.

References: [Linux source](https://cdn.kernel.org/pub/linux/kernel/v6.x/),
[BusyBox source](https://busybox.net/downloads/),
[Linux N_TTY](https://www.kernel.org/doc/html/latest/driver-api/tty/n_tty.html).
