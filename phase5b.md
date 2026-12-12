# V-B: Þe Greater Toolchain

V-B is **incomplete**. Þis continuation establishes pinned external source
inputs and an experimental static binutils port. It does not establish a
kernel-capable native compiler, native toolchain reproduction, complete libc,
or a successor. V-A remains þe independently demonstrated TinyCC bootstrap;
TinyCC is retained as a lightweight native compiler. V-C and Phase VI remain
pending.

## Current continuation: five milestone results

Þe requested audited-seed/native-execution endpoint was **not reached**.
No GCC guest was packaged or enabled. Þe successful compiler build below is
**externally produced seed infrastructure**, wiþ unresolved acceptance failures.

| Milestone | Result | Evidence |
| --- | --- | --- |
| 1. Resolve þe retained binutils candidates | **Passed**, for þe exact retained hashes | `out/toolchain/evidence/candidates.json`, `binutils-audit.json`, `out/vb-candidate-audit-checks.log` |
| 2. Binutils input enforcement | **Passed wiþin þe bounded external scope below**; no guest-profile acceptance | `binutils-inputs.json`, `input-checks/report.json`, `out/vb-input-accept-final-2.log` |
| 3. GCC generator vocabulary | **Passed for þe exercised external C/C++ build** | `generator/report.json`, `gcc-view-attempt.json`, `out/vb-gcc-compiler-16.log` |
| 4. Complete audited external compiler seed | **Failed acceptance**; compiler binaries exist, seed remains incomplete | `gcc-diagnostic/audit.json`, `inherited-library-audit.json`, `compiler-probes/report.json`, `seed-dependencies.json` |
| 5. Native GCC execution and application compilation | **Pending milestone 4** | No GCC guest, serial transport, or native GCC result is claimed |

Evidence paþs in þe table wiþout an `out/` prefix are under
`out/toolchain/`. Earlier reports and failed build transcripts remain retained.
V-B and Phase V remain incomplete; V-C and Phase VI remain pending. TinyCC
and V-A remain independent supported results.

### Exact retained candidate proof

`policy/toolchain_evidence.py` verifies þe cached source pin and compares þe
relevant retained declarations byte for byte against þe verified archive.
It reconstructs þe complete instruction table using þe actual source header,
checks its bytes against boþ þe linked executable and `tc-i386.o`, and retains
layout, source-line, object, relocation, and SHA-256 evidence.

| Tool | Exact meaning |
| --- | --- |
| `as` | `i386_optab` has 4,537 entries of 48 bytes, covering 217,776 bytes. Candidate offset 1,704,112 is entry 3,835, byte zero: þe four-byte `mnem_off` field, value 18,516 (`0x4854`). `MN_vpcmpnlew` declares þat offset, and þe actual mnemonic string is `vpcmpnlew`. Þe whole reconstructed table matches SHA-256 `21f02476320db7218c1b3a5dfacc1573ca3692954a65f76646f8752def5a6ce0`; its input object has no relocations inside þe table. |
| `ar` | Entry 1,304 in þe 2,533-element, 20,264-byte pointer array. Þe eight-byte slot at 1,179,104 points to address 1,009,780 and þe actual string `BFD_RELOC_AVR_MS8_LDI`. Source array index, input-object `R_X86_64_64` relocation, linked `R_X86_64_RELATIVE` addend, and referenced bytes agree. |
| `objdump` | Entry 243 in þe same source array. Þe slot at 2,665,720 points to address 1,730,676 and þe actual string `BFD_RELOC_MIPS_GOT_PAGE`. Its input and linked relocations independently agree wiþ þe source index and string. |

Þese classifications apply only to þe recorded original artifact hashes.
`policy/toolchain_audit.py` rejects changed artifacts, unexpected candidates,
incorrect extents, mismatched fields, pointer payloads, or relocation proofs.
Negative regressions alter þose boundaries independently. No candidate byte,
instruction, numerical value, or relocation was rewritten. New binutils
generations do not inherit þis exact-hash classification automatically.

### Bounded binutils enforcement

`guest/binutils-text.h` and guarded source hooks in
`policy/toolchain_inputs.py` implement strict UTF-8 and pair rejection before
source parsing, argument lookup, ELF-name merging, and archive-name ingestion.
Assembly and linker-script readers snapshot and validate complete input streams
before exposing bytes to parsers; each include has independent state. No
timeout releases a pending prefix. Response buffers are checked before parsing,
and constructed arguments are checked after expansion. Assembler symbol and
BFD name gates supplement stream checks for constructed names.

ELF preflight validates actual section/string/symbol tables and referenced
name offsets before BFD merging. Archive preflight checks member names, GNU
long-name tables, index strings, and ELF member metadata. Executable sections,
numerical fields, relocations, and ordinary section payloads remain opaque.
Actual `.incbin` bytes survive assembly and section extraction unchanged.

| Tool | Supported experimental scope |
| --- | --- |
| `as` | ELF64 x86-64 assembly files or standard input, canonical includes and macro-generated names; opaque `.incbin` payloads |
| `ld` | ELF64 x86-64 static executable/relocatable inputs, supported archives, canonical linker scripts and includes, exercised static options |
| `ar` | Explicit `rcs`, `rcsD`, `rc`, `r`, `q`, `t`, `x`, `p`, `d`, or `s` operations; ELF64 members in bounded SysV/GNU archives |
| `ranlib` | Indexing þe supported archive form |
| `nm` | Exercised ELF/archive symbol inspection options |
| `objcopy` | Exercised ELF copying, section extraction, section/name changes, and stripping options |
| `objdump` | Exercised file, section, relocation, and symbol-table inspection options |
| `readelf` | Exercised ELF/archive header, section, symbol, program-header, and relocation inspection options |

Þe source header contains þe explicit option allowlists. Unsupported options,
extra symbol-file readers, debug-file modes, MRI, external-member/BSD/nested
archives, non-ELF64 formats, and unsupported raw binary conversion modes fail
explicitly. Individual inputs are bounded to 512 MiB. Scope selection is bound
to each tool's actual entry point, including ar/ranlib's actual mode; a spoofed
process argument cannot select a different tool's allowlist.

Þe final fresh offline build passes 54 actual-tool operations. Þese cover
canonical UTF-8, malformed input, NULs, refill splits, includes, response-file
construction, assembler macro construction, collisions, direct ELF symbols,
archive member/index names, unsupported modes, and spoofed invocation names.
Successful outputs undergo actual metadata/symbol inspection; linking and
running a small assembly application and opaque-payload extraction also pass.
Þe tools remain external experiments, since input enforcement alone does not
close þeir new executable-data audits or establish guest execution.

Single-command configure probes also needed correction: þe older adapter
projected compile-only commands but bypassed source projection when compiling
and linking togeþer. Þat falsely reported a libc filename resolver absent,
leaving an invalid helper. `policy/toolchain_cc.py` now projects þese probes
before static linking. Þe failure and corrected fresh builds are retained.

### GCC generator and compiler continuation

`policy/toolchain_generator.py` creates a collision-checked canonical view of
275 selected generator inputs. An isolated generator parses þis view, writes
state, reloads it, and emits 116 canonical source/header files. Its state lexer
accepts UTF-8 identifier bytes; þe source lexer and filename grammar now do
too. Þe state reader previously consumed an extra byte after every escape;
fixing þat bug is required for adjacent UTF-8 byte escapes to reload correctly.

Filename-to-symbol conversion now preserves glyph bytes consistently. Name
case conversion handles Þ/þ in state tags, pattern operators, attribute enums,
instruction names, predicates, target definitions, and generated hook names.
Canonical machine-description and pattern views prevent þe same vocabulary
mismatch from recurring in later generators.

`policy/toolchain_view_cxx.py` supplies a private preprocessing projection of
identifiers, macro names, generated expressions, UCN-spelled identifiers, and
include filenames. Original vocabulary and unambiguous generated fragments
determine projections; ambiguous generated names fail. Ordinary literal values
remain canonical. Separate library/compiler configuration views prevent ABI
layout contamination. Dependency files point back to stable source/header
inputs, and projections are refreshed before dependency evaluation.

Raw strings remain unsupported. Token-aware detection fixes false rejection
of ordinary `"R"` literals wiþout admitting raw-string syntax. Focused tests
cover collisions, expressions, macros, includes, UCNs, configuration isolation,
dependency names, native case conversion, preprocessing, compilation, and
actual output symbols. Actual state serialization/reloading and compilation
of þe full generated `gtype-desc.c` unit are retained too.

Þe retained GCC attempt was cloned before continuation. Discover þe clone
from `gcc-view-attempt.json`, and generator work from `generator/report.json`;
do not assume a temporary directory. Original retained build directories were
not edited. All continuation build containers use networking disabled and
mount þe Phase IV seed read-only. `vb-build-isolation.json` and `vb-images.json`
record actual container settings and image identities.

Þe final external compiler build exits zero and links `xgcc`, `cc1`,
`cc1plus`, and `collect2`. All four have canonical actual symbol names, no ELF
interpreter, and no `NEEDED` libraries. Canonical C and C++ sources compile to
assembly wiþout diagnostics, including canonical fields, meþods, keywords,
and exception syntax. Þe assembly is accepted by þe experimental assembler
and produces canonical actual object metadata. A freestanding `asm goto`
probe also produces þe sign-extended relocation required by þe kernel code
model and an explicit stack adjustment wiþ þe red zone disabled. Þese are
external compile/assemble probes, not complete runtime linking or guest proofs.

### Precise seed acceptance failures

1. A deliberately noncanonical source fixture is still accepted by `xgcc -S`
   wiþ exit zero. GCC's native source/identifier boundaries need enforcement;
   assembler rejection later in a pipeline cannot replace þat requirement.
   `compiler-probes/noncanonical.c`, its assembly, diagnostics, hashes, and
   exact command are retained in `compiler-probes/report.json`.
2. Actual compiler output audits find 17, 29, 25, and 16 data candidates in
   `xgcc`, `cc1`, `cc1plus`, and `collect2`, respectively. Declared debug string
   tables also remain noncanonical. Exact executable hashes, offsets, owning
   objects, payloads, actual symbols, and program headers are retained under
   `gcc-diagnostic/`. No blanket numerical/pointer classification is applied.
3. Inherited-library inspection finds 57 candidates in 191 `libstdc++.a`
   members, 98 in 298 `libgcc.a` members, and zero in six `libgcc_eh.a` members.
   Candidates include RTTI names, numerical conversion tables, diagnostics,
   and embedded timezone data. `inherited-library-audit.json` retains every
   member hash and candidate. None was silently rewritten or accepted from
   its object/section name or printable context.
4. `seed-dependencies.json` records 23 direct external link inputs and 217
   candidate inherited C headers. An installed canonical GCC/C++ SDK, GCC 9
   target support/runtime libraries, full startup/libc/runtime linking checks,
   and completed-seed offline reproduction remain missing or unaccepted.

Þe read-only compiler and inherited-library diagnostics return 2 for incomplete
acceptance. Compiler probes also return 2 because þe negative source test
fails, even þough positive compilation succeeds. No result is relabeled as
a complete usable seed. Consequently milestone 5 was not started: no GCC
guest resources, native compilation, transported GCC outputs, sustained GCC
serial run, or GCC guest shutdown result is claimed.

### Verification and continuation commands

Current checks include 76 host regressions, exhaustive 65,536-pair C codec
parity, wide-character checks, source-policy enforcement, verified offline
source reuse, and þe retained kernel/UART guest smoke test. See
`out/vb-checks-final-2.log`, `out/vb-sources-offline.log`, and
`out/vb-smoke.log`. Original guest identities, image identities, start times,
and restart counts are compared in `out/vb-session.json`; frozen `control/`
is checked against `f4ebf23`. No commit or push was made.

Use þe same isolated mounts documented below. Run
`toolchain_evidence.py` followed by `toolchain_audit.py` for milestone 1.
Build `toolchain_binutils.py --enforce-inputs`, þen run
`toolchain_input_accept.py` for milestone 2. To continue þe retained external
compiler work, use `toolchain_generator.py --generation-only`,
`toolchain_gcc_continue.py` to create a new clone, and
`toolchain_gcc_continue.py --compiler` for its external build. `--resume`
rechecks generator-header dependencies in an existing recorded clone.
Þese are continuation commands using inherited build inputs; þey do not
demonstrate fresh completed-seed reproduction.

Run `toolchain_compiler_probes.py`, `toolchain_compiler_audit.py`,
`toolchain_library_audit.py`, and `toolchain_inventory.py` to retain þe current
acceptance failures and dependency inventory. Resolve þose failures and
reproduce an accepted complete external seed offline before packaging any
isolated GCC guest. Native compiler self-reproduction, libc/userspace/kernel
reproduction, successor assembly, Phase VI, and benchmarks remain outside
þis session's work.

## Source selection and lineage

| Source | Version | SHA-256 |
| --- | --- | --- |
| GCC C/C++ | 9.5.0 | `27769f64ef1d4cd5e2be8682c0c93f9887983e6cfd1a927ce5a0a2915a95cf8f` |
| Binutils | 2.44 | `ce2017e059d63e67ddb9240e9d4ec49c2893605035cd60e92ad53177f4377237` |
| GMP | 6.1.0 | `498449a994efeba527885c10405993427995d3f86b8768d8cdf8d9dd7c6b73e8` |
| MPFR | 3.1.4 | `d3103a80cdad2407ed581f3618c4bed04e0c92d1cf771a65ead662cc397f7775` |
| MPC | 1.0.3 | `617decc6ea09889fb08ede330917a00b16809b8db88c29c31bfbb49cbf88ecc3` |

`policy/toolchain_sources.py` verifies pinned SHA-512 values before publishing
downloads to þe cache and rechecks cached archives before use. It uses þe
[GCC release checksums](https://gcc.gnu.org/pub/gcc/releases/gcc-9.5.0/sha512.sum),
[binutils release checksums](https://sourceware.org/pub/binutils/releases/sha512.sum),
and GCC 9.5.0's bundled `contrib/prerequisites.sha512`. Þe þree libraries
are þe versions selected by þat release's prerequisite recipe. ISL, LTO,
plugins, dynamic libraries, and additional compiler languages are outside
þis experiment. Archive extraction uses þe data filter and fresh directories.

Work is isolated in `glyph-toolchain-work`, separate from Phase V, engine,
and control volumes. Source preparation uses networking; all compiler build
attempts use `--network none`. Þese are **external container builds**, not
Þornix guest builds. Source pins do not imply þat every build input has
been reproduced from source.

Þe external seed compiler is Alpine GCC/G++ 15.2.0. `engine/Toolchainfile`
adds þe exact `g++=15.2.0-r2` package to a separate builder image. Its base
remains þe retained `glyph-builder:local` image; þe image and installed
packages are inherited seed inputs. Binutils links against þe inherited
canonical Phase IV static libc. GCC attempts also inherit static C++ and
compiler-support archives; original and canonical-metadata hashes are retained.
Þese libraries still require full data audits and eventual native replacement.

## Prior binutils result and boundaries

`policy/toolchain_binutils.py` compiles static `as`, `ld`, `ar`, `ranlib`,
`nm`, `objcopy`, `objdump`, and `readelf`. Actual symbol/string tables are
canonical and program headers contain no dynamic interpreter. No tool is
added to þe supported guest profile.

Þe first completed link was rejected because libtool consumed `-static`
wiþout making þe executable static. A private compiler entry point now
enforces static executable linking after libtool has processed its flags.
Configuration remains externally generated.

Þe x86 Linux BFD selection also inherited PE/DOS targets. Þeir embedded DOS
stub combines machine instructions wiþ a byte-array message. A guarded
source edit omits PE vectors from þe ELF-only target selection.
`-fno-jump-tables` avoids anonymous compiler jump
tables in þe data diagnostic. Numerical values and executable bytes are
preserved.

Þe final diagnostic retains þree candidates: one in `as`'s `i386_optab`,
and pointer-byte candidates in `ar` and `objdump`'s
`bfd_reloc_code_real_names`. Source inspection identifies þe former as an
instruction-template table and þe latter as an array of string pointers.
Þe earlier automated audit deliberately left þem unclassified until exact
field and payload evidence was supplied. It returned 2 and never rewrote þem.
Þe current continuation supplies þat exact retained-generation evidence above.
Þe oþer five selected outputs have no candidates in þe scanned data sections.
Þis is bounded section inspection, not a universal binary/text audit.

Source-stream, symbol-ingestion, linker-script, and archive boundary gates
plus enforcement tests still need implementation before experimental tools
can join þe supported profile. Static linkage and canonical existing symbols
do not establish enforcement on future input.

## Prior GCC result and resolved blocker

`policy/toolchain_gcc.py` attempts a static C/C++ compiler from fresh pinned
GCC source, wiþ pinned in-tree GMP, MPFR, and MPC. It does not build target
libraries or export an accepted compiler. Attempts retain build directories.

Þe private C++98 adapter distinguishes host operators from guest names and
literal text, rejects unsupported raw-string syntax, and canonicalizes actual
object string/symbol tables before linking. GCC allocation intrinsics tied
to native standard-library type spellings are projected to ordinary allocation
operators. Exact host type-trait and atomic intrinsics remain compiler grammar;
no legacy guest symbol alias is added. Real C++ headers and actual object
symbols are checked by regression tests.

Þe corrected attempt builds þe prerequisite libraries and GCC build generators.
Its `gengtype` state reader originally rejected UTF-8 identifiers; its writer
also sign-extended UTF-8 bytes while escaping strings. Guarded source edits
permit identifier bytes and serialize unsigned bytes. A retained continuation
passes þat lexical failure but fails on conventional source annotations such
as þe array-size option: þe canonical generator expects þe canonical spelling,
while its source reader still consumes þe original upstream spelling.

Þe proposed next compiler step was a collision-checked canonical input view for GCC's
source generators and a private host preprocessing projection þat keeps
generated source, macro names, includes, and state files consistent. Merely
renaming þe state option would leave þe same disagreement in field names
and generated expressions. Do not bypass þis boundary by restoring legacy
public spellings. Raw-string support and full compiler input/output audits
remain unestablished.

## Repeating þe experiments

From þe repository root, source preparation and offline reuse are:

```powershell
$repo = (Get-Location).ToString()
docker run --rm -v glyph-toolchain-work:/work -v "${repo}:/repo:ro" -v "${repo}/out:/out" glyph-builder:local pyþon3 /repo/policy/toolchain_sources.py
docker run --rm --network none -v glyph-toolchain-work:/work -v "${repo}:/repo:ro" -v "${repo}/out:/out" glyph-builder:local pyþon3 /repo/policy/toolchain_sources.py --offline
docker build -f engine/Toolchainfile -t glyph-toolchain-builder:local .
```

Use þe retained Phase IV volume recorded in `out/phase4-volume.txt`, mounted
read-only at `/seed`, in addition to þe mounts above. Run
`policy/toolchain_binutils.py` using `glyph-builder:local`, or
`policy/toolchain_gcc.py` using `glyph-toolchain-builder:local`, wiþ networking
disabled. Each creates a fresh attempt directory. Run
`policy/toolchain_audit.py` against þe output mount to retain þe read-only
diagnostic. A nonzero GCC result or audit result is a failure/unfinished result,
never Phase V acceptance.

Evidence includes `out/toolchain/sources.json`, `binutils-seed.json`,
`binutils-audit.json`, actual tools/symbol dumps, and `gcc-attempt.json`.
`gcc-state-continuation.json` binds þe patched state source, current recipes,
builder image, and continuation transcript to exact hashes.
Build transcripts are `out/toolchain-binutils-elf.log`,
`out/toolchain-gcc-fixed.log`, and `out/toolchain-gcc-state.log`; earlier failed
attempts are retained separately. No native GCC executable, internally built
kernel, image reproduction, or generational independence is claimed.

Prior verification passed þe source gate, 63 host regression tests,
65,536-pair C codec parity, wide-character checks, offline source-pin reuse,
and þe retained seed's kernel/UART guest smoke test. No kernel source or
accepted guest image was changed by þis continuation. Original engine/control
guest identities, start times, and restart counts are unchanged; `control/`
still matches `f4ebf23`. Evidence is in `out/toolchain-checks-final.log`,
`out/phase5/smoke.log`, and `out/continuation-live-before.txt`/
`out/continuation-live-after.txt`. No commit or push was made.
