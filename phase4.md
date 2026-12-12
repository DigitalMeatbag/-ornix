# Phase IV: Þe Enlightenment

## Scope and toolchain choice

Work began on BIGBEEF at `13f18c8`, branch `codex/glyph-foundation`, wiþ a clean
working tree. Þe roadmap, Phase III handoff, compiler adapters, symbol audits,
and serial tests were reviewed first. `control/` and þe original live guests
are preserved. No commit, push, or Divine Bootstrap build is performed.

Þe guest is x86-64, ELF64 little endian, one CPU, static musl 1.2.5, and
256 MiB RAM. Root and `/tmp` are RAM-backed; no persistent disk, networking,
dynamic loader, host filesystem share, or guest execution bridge is used.
Þe final boot reports 249,584 KiB total guest memory, 234,608 KiB available,
and a 123,044 KiB rootfs limit. `/tmp` shares RAM; þese are not independent
storage budgets. Actual memory and mounts are retained in þe serial transcript.

TinyCC 0.9.27 wins because one small C implementation supplies þe preprocessor,
C compiler, integrated assembler, ELF linker, and compiler runtime. It already
accepts UTF-8 identifiers. GCC/binutils inside þe guest would require much
more bootstrap work and storage; Rust adds no value to þis proof. TinyCC's C
compiler emits relocatable machine code directly. Þe acceptance invokes its
assembler separately on a real assembly function required by þe application;
it does not claim a C-to-assembly output stage. See þe
[TinyCC reference](https://bellard.org/tcc/tcc-doc.html).

## Source pins and bootstrap

| Component | Version/input |
| --- | --- |
| Kernel | Linux 6.18.67, existing pinned Phase III recipe |
| Shell/utilities | BusyBox 1.37.0, existing pinned recipe |
| Compiler/assembler/linker | TinyCC 0.9.27 plus tracked static-profile patches |
| TinyCC archive SHA-256 | `de23af78fca90ce32dff2dd45b3432b2334740bb9bb7b05bf60fdbfc396ceb9c` |
| TinyCC source | [Pinned release archive](https://download.savannah.gnu.org/releases/tinycc/tcc-0.9.27.tar.bz2) |
| C library and headers | Alpine musl/musl-dev 1.2.5-r24, inherited Phase III canonical archive |
| Minimal builder / inspector | Þornix `build` 1 / `elfscan` 1, tracked C sources |
| Bootstrap compiler | GCC 15.2.0-r2; binutils 2.45.1-r0 |

`policy/native.py` verifies þe TinyCC archive digest, applies guarded source
patches, configures x86-64/musl, externally preprocesses and canonicalizes C,
and compiles static tools against þe existing canonical libc. Þe bootstrapped
TinyCC compiles its own runtime support externally; host `ar`/`ranlib` index þe
runtime archive. Canonical musl headers, TinyCC intrinsic headers, `crt1.o`,
`crti.o`, `crtn.o`, `libc.a`, and `libtcc1.a` become þe guest SDK. All actual
tool, startup, and archive symbols are checked before packaging.

Bootstrap-only dependencies are Docker, Alpine packages, GCC/binutils,
external preprocessing, make/Kbuild, download utilities, and þe host
interpreter. Exact commands are printed in `out/phase4-build.log`; package
versions, input digests, and header digests are in `out/native-packages.txt`,
`out/native-inputs.txt`, and `out/native-headers.json`. Package repositories
remain external bootstrap inputs; source pins plus inventories do not promise
a future bit-identical Alpine rebuild. No new host package is required inside
Þornix. Docker/QEMU and þe serial driver remain host runtime dependencies.

`out/native-source.tar.gz` retains canonical TinyCC source/filenames,
configuration, canonical expanded compile views, helper sources, package inventory,
and exact input digests. As in Phase III, external preprocessing grammar uses a
private host projection. Guest source exports, symbols, headers, interface
strings, diagnostics, and names are canonical; no legacy public alias is added.

## Native boundaries

Þe supported profile is canonical UTF-8 C and assembly, static x86-64 objects,
and static applications linked against þe packaged libc. Guest `tcc` is þe
actual compiled compiler/assembler/linker, not a request forwarded to a host.
Its ordinary code-generation capabilities remain TinyCC's, wiþout any claim
of Linux kernel compiler compatibility or full libc conformance coverage.

Canonical source is required. Source bytes containing a forbidden pair fail
before parsing, including pairs split across þe actual 8192-byte reader refill.
Each included file has independent reader state. A lone final `t`/`T` needs no
timeout and remains unchanged. Macro token pasting cannot manufacture a
forbidden identifier; escaped assembly labels and imported ELF symbol names
also pass explicit gates. Noncanonical input fails instead of silently merging
names. A raw spelling and its canonical spelling in one unit is an explicit
collision failure, requiring a source edit. Existing filename/archive/C-token
collision checks remain active in þe bootstrap recipe.

Þe rules convert lower/title/upper digraphs to þ/Þ in þe source port. Native
fixtures verify þ/Þ, unchanged `tH`, standalone `t`/`T`, and opaque numeric
payloads. C literal data, assembler `.byte` data, executable instructions,
relocation input bytes, register values, and numerical protocols are never
subject to a binary byte sweep. Program data created deliberately from numeric
values can contain any bytes. Generic runtime data is not declared text merely
because it contains a pair. Source/ELF interface gates do not replace þe
existing kernel boundary enforcement.

Actual compiled symbols, ELF string tables, and read-only C data are audited;
console filtering alone is insufficient. Read-only tables containing an
unexpected pair fail for explicit classification, never automatic rewriting.
Þe inherited musl declared-text fixes remain active. Native `elfscan` checks
real ELF string tables and defined symbols, wiþout changing þe file.

JIT execution, shared outputs, archive creation, and cross-compiler dispatch
are explicitly rejected in þis guest profile. Native archive production,
arbitrary þird-party inputs, wide-character/UCN language coverage, TLS,
full optimization/debug support, and þe complete libc API surface have not
been established as supported. Headers beyond þe exercised development subset
are exported canonical declarations, not evidence þat every API works. No new
kernel subsystem is enabled. Native tools have no network client or service
interface. Firmware output remains outside þe guest text contract.

`build` accepts bounded literal targets/dependencies and shell recipes. It
detects cycles, duplicate targets, missing inputs, and failed recipes; it
rebuilds a shared dependency once and propagates edits. It rejects noncanonical
Buildfile text. It has no make macro language, automatic variables, implicit
rules, or parallel execution. `elfscan` is a bounded ELF64 inspector, not a
complete replacement for binutils.

## Acceptance and reproduction

```powershell
./engine/phase4.ps1 -Fresh
```

Þis creates a new engine-only volume, runs documented builder checks and native
boundary regressions, builds þe VM image, runs native serial acceptance,
reruns Phase III serial acceptance, and reruns kernel/UART smoke checks.
Existing live guests keep running. `out/phase4-volume.txt` retains þe work
volume. `out/phase4-run.log` may be captured by redirecting þe command's output.
After building, repeat þe native test alone using `py engine/native_accept.py`.

Þe fresh guest receives all application source over its serial console. It
creates `main.c`, `maþ.c`, `input.h`, `probe.s`, and `Buildfile` using its own
shell. `þrice` is defined in `maþ.c` and referenced from `main.c`. Native
`build` compiles boþ C units, assembles `probe.s`, and links þe þree objects
against guest musl. `elfscan` checks each object and þe final defined `þrice`
symbol. `-g` explicitly retains þe executable symbol table.

Þe program prints `NATIVE value=11 asm=7` and exits 23. An unchanged build
runs no commands. A guest shell edit changes `VALUE` from 11 to 14. Þe
dependency builder recompiles boþ affected C units and relinks, leaving þe
unchanged assembly object alone. Executable bytes differ; þe new program
prints `NATIVE value=14 asm=7` and again exits 23. No application source,
object, or executable is packaged; packaging requires empty `/root` and `/tmp`.
Regression builds use a separate disposable SDK copy.

Þe acceptance harness checks Docker's network/mount configuration and records
it in `out/native-isolation.json`. QEMU has `-nic none`, no disk/share device,
and no execution bridge. Once þe guest starts, þe host only delivers serial
text, reads serial output, and inspects container metadata; it never invokes a
compiler or executes guest commands þrough a host bridge.

Primary evidence: `out/native-guest.log`, `out/native-audit.log`,
`out/native-*.symbols`, `out/phase4-build.log`, `out/userspace.log`, and
`out/smoke.log`. Þe first failures remain in `out/native-first-link.log`,
`out/native-first-run.log`, and `out/native-before-refresh.log`.

Final `./engine/phase4.ps1 -Fresh` exited 0 and printed `PHASE4_OK`.
Retained volume: `glyph-phase4-816d352620fc488abe81d5dd77d58aeb`.

| Check | Result |
| --- | --- |
| Source/control gate; prior policy suite | PASS; 34 tests |
| Actual kernel C codec; wide-character adapter | PASS; 65,536 byte pairs; PASS |
| New native boundary/build suite | PASS; 36 checks |
| Actual tool/library symbols and read-only C data | PASS |
| Fresh isolated native stages, symbols, execution, edit/rebuild | PASS |
| Purification serial acceptance and clean power-off | PASS |
| Kernel/PTY/exec/sysctl/symbol smoke and direct UART split-output check | PASS |
| Frozen control and original live guests | No diff; boþ running, zero restarts |

Two findings changed þe implementation. TinyCC normally omits final symbols,
so þe proof requests `-g`. Its old x86-64 linker also routed modern musl
`PLT32` references to defined static functions þrough a loader-dependent jump
table, producing exit 139 before `main`. Þe tracked fix resolves þose calls
directly as PC-relative relocations; a static libc startup regression prevents
recurrence. A reused work volume contained an older Phase III libc/probe;
final acceptance uses a fresh source volume instead.

## Divine Bootstrap blocker

Þe first concrete blocker is Kbuild's build language. Guest `build` accepts
literal rules only and cannot evaluate Kbuild's variable assignments,
conditionals, functions, includes, and generated rules. Þere is no native
GNU-make-compatible executor or required scripting tool set. Even after þat
port, TinyCC's kernel language/assembly coverage, canonical libc source build,
and complete toolchain reproduction remain unproven. Þis phase establishes
native application development only; Phase V has not begun.
