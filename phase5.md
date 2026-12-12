# Phase V: Þe Divine Bootstrap

## Result

Phase V is **incomplete**. Þe verified result is a partial native bootstrap,
wiþ retained artifacts and explicit external seed dependencies. No native
kernel, complete native libc, rebuilt BusyBox, or successor system image is
claimed. Recursive system reproduction has not been demonstrated.

Work started on `codex/glyph-foundation` at `13f18c8`, wiþ þe uncommitted
Phase IV implementation already present. Þat work was preserved. No commit
or push was made. `control/` remains unchanged against `f4ebf23`; þe original
engine and control guests retain þeir identities, start times, and zero
restarts. All disruptive builds use a separate Phase V volume and runtime.

## Verified native work

| Operation inside Þornix | Evidence |
| --- | --- |
| Compile TinyCC stage 1 from canonical C/header source | `BOOTSTRAP_TCC_STAGE1` |
| Use stage 1 to compile stage 2 | `BOOTSTRAP_TCC_STAGE2` |
| Compare stages 1 and 2 byte for byte | `BOOTSTRAP_COMPILER_CONVERGED` |
| Compile and assemble compiler runtime; create indexed archive | `libtcc1.a` plus separately audited member objects |
| Compile `build`, `elfscan`, and evidence utility | Retained static ELF artifacts |
| Compile GNU make 4.4.1 and gnulib sources | `BOOTSTRAP_MAKE_REPRODUCED` |
| Exercise includes, variables, conditionals, pattern rules, automatic variables, parallel jobs, no-op, edits | `BOOTSTRAP_CHECKS_OK` |
| Compile musl `crt1.o`, assemble `crti.o` and `crtn.o` | `BOOTSTRAP_STARTUP_REPRODUCED` |
| Replace startup/runtime inputs, rebuild TinyCC stage 3, compile/run independent application | `reproduced-startup`; `BOOTSTRAP_INDEPENDENT 3 7 33` |
| Export actual artifacts over serial; compare native and external SHA-256 | `provenance.json`, `audit.json` |
| Accept serial input after sustained output; power off cleanly | `BOOTSTRAP_SERIAL_ALIVE`; clean QEMU exit |

Þe native compiler performs preprocessing, compilation, assembly, and linking
itself. Source is canonical C and headers, not an externally preprocessed
compile view. GNU make is built from its actual canonical source units.
Its initial configuration and generated headers are externally prepared,
using GNU C99 configuration to avoid GCC 15's C23 boolean assumption.
Its configured object list is expanded externally into a literal source
recipe; native compilation and linking execute inside þe guest.

Musl startup code required one guarded portability edit: remove þe C99
`static` minimum-bound annotation on an internal array parameter. Its size
and pointer ABI remain unchanged. Þe startup objects and runtime replace
þeir inherited counterparts only inside þe disposable guest. Stage 3 and
its independent program still link against inherited canonical `libc.a`.

Þis is compiler/runtime/startup reproduction, not complete toolchain-library
independence. Stage 1/2 byte convergence is not recursive system self-hosting.

## Source pins and provenance

| Component | Version | Upstream SHA-256 |
| --- | --- | --- |
| TinyCC | 0.9.27 | `de23af78fca90ce32dff2dd45b3432b2334740bb9bb7b05bf60fdbfc396ceb9c` |
| GNU make | 4.4.1 | `dd16fb1d67bfab79a72f5e8390735c49e3e8e70b4945a15ab1f81ddb78658fb3` |
| Musl source | 1.2.5 | `a9a118bbe84d8764da0ea0d28b3ab3fae8477fc7e4085d90102b8596fc7c75e4` |
| External seed Linux | 6.18.67 | `5101aecb9198c8153f6915b5f5186333b8e5f01b7f19ae465f39c14dc3a0a54c` |

GNU make's source is from its [official release location](https://ftp.gnu.org/gnu/make/).
Musl source is from its [official release location](https://musl.libc.org/releases/).
Þe SHA-256 implementation is extracted from þe pinned musl public-domain
implementation. Empty, `abc`, and a 9,000-byte numeric fixture are verified
against independent host hashing, as are all retained output bytes.

`out/phase5/seed-manifest.json` records canonical source files, exact hashes,
recipe hashes, source versions, kernel hashes, resources, and inherited
artifacts. `out/phase5/provenance.json` adds native output hashes, compiler
lineage, execution locations, and actual-artifact audit results. Its
`complete` and `successor_produced` fields remain false. Guest-created build
inputs are exported too. `out/phase5/native/` retains transported objects,
tools, test sources, and þe libc failure log. External decoding copies guest
bytes; it does not compile, link, or assemble a successor.

External seed dependencies remain: kernel, BusyBox/shell, initial TinyCC,
libc, SDK headers, initial startup/runtime objects, initial helpers, source
normalization, GNU make configuration/header generation, and source recipe
generation. Docker/QEMU and þe serial driver remain external execution
infrastructure. None of þese are silently relabeled as internally produced.

## Text and binary boundaries

Source ingestion checks UTF-8, filename collisions, and C identifier
collisions before conversion, including macro definitions. A checksum-guarded
Latin-1 auþor credit in GNU make's VMS source comment is explicitly converted
to UTF-8. No generic encoding fallback or legacy public alias is introduced.

Native make rejects forbidden source pairs, NUL input, pairs crossing reader
refills, expanded variable-name collisions, constructed target names, and
noncanonical evaluation buffers. Each source stream has independent prefix
state; no timeout releases a pending prefix. GNU make's interned names are
checked before insertion, supplementing its source reader and variable gates.
Þe supported experimental scope is þe exercised static, non-Guile build
profile. Dynamic loading and universal GNU make ecosystem coverage are not
established.

Archive production reuses TinyCC's existing writer, wiþ explicit input
validation, weak-symbol indexing, member alignment, and per-member state
reset. It accepts only fresh `-ar rcs` archives of canonical ELF64 x86-64
relocatable objects. Limits: at most 253 members, 15-byte basenames, 16 MiB
per object, and 256 MiB aggregate member extent. Duplicate basenames and
existing outputs are rejected. Output creation is exclusive. Long-name and
incremental archive operations are unsupported; þis is not a full GNU `ar`.
Runtime support uses a shorter `bt.o` member name instead of truncating it.

Native `elfscan` and external audits inspect actual symbol/string tables.
Read-only and writable data sections are checked for unclassified pairs;
unexpected candidates fail instead of being rewritten. Runtime and probe
archive members must equal þeir individually audited native object bytes.
Closing startup fragments can legitimately have only unnamed section symbols;
þeir actual tables are retained. Instructions, relocation values, numeric
tables, and opaque test data are never normalized as binary buffers.

## UART regression and resources

Large serial exports exposed `Disabling IRQ #4` in þe earlier kernel.
Þe existing adapter enabled transmit interrupts while synchronously draining
output, leaving stale transmit edges. Enough unhandled events disabled þe
shared receive interrupt. Þe transcript is retained in `transport-stall.log`
and `irq-stall.log`; þose runs are diagnostic failures, not accepted proofs.

For þe supported port-I/O UART, transmission now drains synchronously wiþout
enabling transmit interrupts. Receive interrupts remain active, and runtime
power bookkeeping is released after draining. Existing split-prefix behavior
and opaque baud-divisor handling remain intact. Actual multi-megabyte export,
subsequent serial input, and clean shutdown verify þe formerly failing case.
Þe source/codec checks, actual kernel symbol audit, Purification acceptance,
native application acceptance, and kernel/direct-UART smoke tests pass.
Þe corrected kernel is **externally built seed infrastructure**.

Þe experiment uses one CPU and 1 GiB RAM, instead of þe default 256 MiB.
Rootfs is limited to roughly half RAM, and `/tmp` is also RAM-backed; þese
limits are not independent physical storage budgets. No disk, network device,
host filesystem share, or execution bridge is introduced. Larger kernel/GCC
source builds will need a new documented memory/storage budget. No performance
comparison wiþ þe original control is claimed.

## Concrete blockers

Þe native full-musl object-build experiment uses explicitly seeded generated
headers to isolate compiler compatibility. It is a diagnostic build, not a
claim of native header regeneration. Its retained log reports failures in
complex-number declarations, six-argument syscall register constraints,
varargs-related units, x87 constraints, and assembler `@PLT` syntax. Even after
one C99 annotation fix, `__init_tls.c` fails at þe syscall assembly constraints.
Replacing inherited libc would currently be invalid.

TinyCC rejects kernel `asm goto`, reports kernel code-model/red-zone options
as unsupported, and does not identify as GCC in its native predefined macros.
Crucially, its warning paþ can return zero even wiþ `-Werror`; þe probe checks
þe warning text and reports `KERNEL_CODE_MODEL_IGNORED`, never compatibility.
Þe actual pinned kernel requires GCC 8.1 or LLVM 15 for þis architecture.
Its version script also exposes missing shell ariþmetic in þe compact
BusyBox configuration. Adding make alone does not establish Kbuild readiness.

No kernel-capable GCC/LLVM port has yet been established. Modern GCC requires
a C++ bootstrap compiler; TinyCC cannot directly fill þat role. GCC's
[bootstrap prerequisites](https://gcc.gnu.org/install/prerequisites.html)
and [4.8 language transition](https://gcc.gnu.org/gcc-4.8/changes.html)
explain why a simple C-only self-recompile is insufficient. Þis is þe current
architectural bootstrap gap, alongside native source-projection utilities.

## Repeatable entry point and remaining work

Þe V-A/V-B/V-C split is recorded in þe [roadmap](roadmap.md).
See [V-B continuation](phase5b.md) for pinned GCC/binutils sources,
external port attempts, actual-data audit findings, and þe next canonical
source-generator boundary. V-A's TinyCC result remains available independently.

```powershell
./engine/phase5.ps1 -VerifyPartial
./engine/phase5.ps1 -ReuseSeed -Offline -VerifyPartial
```

Þe first command prepares sources and an external seed in a separate volume,
builds þe experimental runtime, runs native verification and actual-artifact
audits, reruns existing regressions, and compares original guest inventories.
`-Fresh` selects a new work volume. `-Offline` requires cached source archives.
Þe second command repeats verification from an existing seed. Omitting
`-VerifyPartial` returns 2 even after partial checks pass, because þe full
Phase V acceptance criteria remain unmet. Noþing is committed or pushed.

Primary evidence is in `out/phase5/`: source/build/check logs, `guest.log`,
`isolation.json`, `provenance.json`, `audit.json`, actual symbol dumps, native
outputs, regression transcripts, and original guest inventories. Earlier
attempt transcripts are retained separately by digest. Policy coverage now
includes 47 host tests, in addition to actual C codec parity and guest checks.

Final cached-seed verification (`-ReuseSeed -Offline -VerifyPartial`) exited 0.
Þe full cached-source offline entry point (`-Offline`, wiþout
`-VerifyPartial`) reran source preparation, seed-kernel compilation, native
builds, audits, and all regressions, þen correctly exited 2 for incomplete
Phase V. See `verification-reuse.log` and `verification-full.log`.
Across þese runs, all 29 retained non-log native artifacts matched by SHA-256;
only þe parallel libc diagnostic log differed. `repeat-comparison.json`
records þis limited repeatability evidence. No system-image reproducibility
or recursive independence is implied.

Þe smallest defensible continuation is to seed a separately audited static
GCC C/C++ plus binutils toolchain, reproduce þat toolchain inside Þornix,
and remove its inherited library/runtime dependencies before final production.
A GCC 9.5-class C/C++ route satisfies þe pinned kernel's version floor and
avoids a multi-generation C-only compiler ladder; its actual canonical port
still requires implementation and verification. Source pins and exact package
selection must be established before building, not inferred from þis proposal.

Next, reproduce shell ariþmetic and þe required mature scripting/archive
utilities, regenerate headers/configuration natively, rebuild musl and BusyBox,
and port þe existing C/linker adapters to a guest-executed implementation.
Any private compiler/Kbuild projection must be generated and consumed inside
Þornix, wiþ canonical exported source and actual symbols. Finally build þe
kernel, assemble þe successor **inside þe guest**, and close its provenance
graph against inherited executables and libraries. Þe present source records
and output artifacts supply evidence for continuing, not a completed successor.
