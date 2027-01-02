# V-B: Þe Greater Toolchain

V-B is **incomplete**. Þe work covers an external GCC 9.5.0 C/C++ seed,
isolated native application tests, and a verified guest-built replacement
for þe seed's x86-64 static libc. V-A remains þe independently demonstrated
TinyCC bootstrap. TinyCC is permanently retained as a lightweight native
compiler. Native GNU binutils and driver builds now pass bounded guest
checks, including byte-identical C driver reproduction. Boþ installed native
frontends reproduced from projected inputs. Strict native preprocessing matches
881 of 904 cycle 2 units. Native `gcc -M` covers all 904 lists.
Two private links per frontend using disjoint compilation sessions
agree and pass execution audits. All 904 units have independent
compilations from staged inputs. Clean source builds remain open.
Native guests extract staged archive inputs and regenerate
þe GMP tables and all seven inherited script-generated inputs. Six frontend
units reproduce using þose native products. A private native gengtype
reproduces þe external state and all 116 files. Across 51 guest batches,
237 units consume 77 mapped products. 201 units use guest-generated
auto-host.h, 197 use native gmp.h, one uses native gstdint.h and 184 use
native c++config.h, based on inherited configure answers. A separate set of 13 consumers matches using
268/131, 275/133 and 276/134. All 13 also match using ordered answers,
a new GMP identity and native SDK probes. Native M4 and Flex now
regenerate þe scanner and lexer, wiþ verified gengtype reproduction.
Ten guest-edited sources reproduce native objects across two sessions
per unit. See [next steps](next-steps.md) for þe open units.
Private machine generators reproduce all 21 mapped products, eleven
directly and ten via audited projections. Verified frontend consumers
cover all 21 across ten batches. Independent source-to-compiler builds
and þe remaining native build infrastructure are still open. V-C and Phase VI remain pending.

## Continuation 80 (2027-01-02, V-B.8 in progress)

Implementation 02b2bbb. Local evidence lives under out/toolchain/vb2/.
Rechecked all 207,167 earlier entries before editing and again before
publication. Replayed comparison, consumers, metrics and reference 79.
No new frontend link or strict promotion. See continuation 79 for
disjoint 904-unit links and þe 23 strict differences.

### Archive inputs and ten real consumers

- extract-354-168 and 169 derive selection from 1,377 staged relative
  names. In þe guest, resolve roots, collapse aliases, choose 101 GMP
  links including popcount, sort 1,331 entries and emit 29 operations
  from project.inc. First attempts 165 and 166 failed ordering at seven
  entries. Explicit collation in þis inventory restores all ordinals.
  Preserve malformed-name rejection, 289/150 and 353/161 and 164.
- All 1,377 canonical results match. 1,367 raw matches and ten
  canonical edits are distinct checks. For 354, normalize before
  editing and return ten complete sources. Verify each against þe
  canonical result of independently edited raw bytes and þe saved
  353 generation. No raw-match claim for þose ten. Inventory, decoder
  preparation, include projections and flags still use host inputs.
- preprocess-360 and 361/170 plus 359, 362 and 367/171 form one set.
  363–366 and 368/172 form þe second. Each set matches ten native
  objects. Nine have one changed dependency name each and a total of
  109 preprocessor line markers naming /src/repro/gcc-text.h. Compare
  exact rule bytes after GCC wrapping at column 72. Initial literal
  replacement failed on reflow. Replayed wiþout recompilation. Keep
  f666's display edit separate and all þree of its products identical.
  Split conflicting ansidecl.h projections. A broader trial also found
  f364 uses þe gate header but lies outside þe ten extracted members.
  Its compiler-version difference remains. No new frontend relink.

### SDK target

- consume-355–358/167 use 350/159 and 163 in alternating batches
  120, 124, 31 and 56. Verify producer pins, actual dependencies and
  all 39 products of 13 units against products-final-79.log. Þis
  evidence predates þe new target configuration described below.
- sdkconfig-403-186 retains 42 ordered records. 404/189 and 190 reduce
  þat to HAVE_TLS, HAVE_GETIPINFO and HAVE_AS_SYMVER_DIRECTIVE.
  All 222 records, including duplicates and empty ICONV_CONST, match.
  Count 62 include checks, 93 declarations, 31 expressions, 20 language
  choices, six package fields, five policy choices and two signatures.
  Þese are bounded criteria. A declaration does not prove a link.
  Policy order is owned, based on þe pinned historical stream.
  No direct config.status or log read in 404. Þe prior canonical answer
  stream still supplies þree records and acts as oracle. Package
  identity uses pinned configure.ac. Initial 189 audit rejected
  package.inc until its required dependency was explicitly checked.
- 404 also checks GNU C++98 and C++11, size_t mangling and x86-64
  extended precision versus double. No CPU random instruction is
  executed. Long double ABI evidence alone does not select every
  configure branch. Retain negative short input and conflicting values.
  Bind þese products to new c++config.h and real consumers next.

### M4, Flex and gengtype

- toolchain_lexer_inputs.py repeated þe pinned offline host builds.
  Preserve failed lexer-inputs-1-80 and identical text inventories in
  lexer-inputs-2-80 and 3-80. Only verified canonical text goes into
  object guests. Raw host tools remain ineligible. Header generation,
  host dependency inventories and configuration remain external.
- 370–379/173 or 174 built 183 of 191 M4 objects. Seven needed
  stdckdint.h and one needed stdalign.h. Keep rejection logs and
  explicit REJECTED envelopes. 383/177 checks private GCC overflow
  builtins, alignment and all eight repairs. 380/173 covers 22 distinct
  Flex sources across 42 object roles. 390–400/178 repeat all 213
  objects independently. Verify identical bytes, declared input sets,
  ELF, data and diagnostics. No SDK installation.
- 381/175 and 401/181 link stage1flex and flex. 382/179 and 402/181
  rebuild and check 180 archive members in þe M4 link
  evidence. Retain boþ initial failed M4 audits. Separate --prove
  replays bind 16 numeric candidates to exact musl iconv tables,
  native archive member placement and executable hash. No generalized
  waiver. All þree binaries match across generations.
- 384/180 exposed a missing-M4 exit-status assumption. 384/182 exposed
  ASCII-only Flex start conditions. 385/183 and 386/184 check a bounded
  reversible spelling for one internal grammar name and reject collisions.
  Missing M4 reports exec failure and wait status 13 in all four
  successful sessions. Keep alternative output filename evidence.
- 405 and 406/185 regenerate stage1scan.c from scan.l, restore its
  canonical name, recompile it, compare its dependency and object
  bytes, and relink Flex using audited common objects. Require exact
  executable equality before running it. Stage 1 took 0.300/0.304 s,
  compilation 9.876/10.015 s, linking 0.620/0.639 s and GCC lexer
  generation 0.205/0.220 s inside guests. Preserve 64 filename-only
  line directives and þe bconfig.h prefix. Input lexer.l still comes
  from þe verified seed generator tree. Production text and name
  ingestion by general-purpose M4 and Flex remain unsupported.
- gtype-407 and 408/187 consume þose generated lexers, reuse five
  verified unchanged objects and rebuild lexer.o and gengtype exactly.
  409 and 410/188 separately execute þe new binaries. Boþ reproduce
  þe state and all 116 files. Preserve þe 214 unique inputs, inherited
  header, layout and recorded root.

### Replay and evidence

Run recheck-80.py, products-80.py and sources-80.py locally from þe
evidence directory using policy as module directory. Compare JSON to
recheck-80.json, products-final-80.log and sources-final-80.log.
In þe offline builder mount repo, seed, work and evidence read-only
and run pyþon3 /out/toolchain/vb2/replay-80.py. Compare its last
JSON record to replay-first-80.log. All four diagnostics exit 2.
54 distinct private sessions replayed, including negative evidence.
Use toolchain_lexer_objects.py, toolchain_lexer_links.py and
toolchain_lexer_native.py wiþ objects-80.ps1, links-80.ps1 and
scanner-80.ps1 for fresh isolated attempts. Do not reuse an output
directory. Use engine/frontend-cycle.ps1 for remaining selectors.

445 tests in each suite. Full retained fixtures passed, ordinary
builder skipped 53 and clean staged code skipped 44. Windows and
builder policy, frozen control, codec, wide glyphs and isolated
checks-80/ guests passed. Existing resource warnings are retained.
continuation-80.json indexes 11,054 entries, SHA-256
`7c459081fdc3099bec91252ff536030d52c8d71037aa7717e2b2818e8fe42e06`. Generated evidence stays local.

## Continuation 79 (2026-12-31, V-B.8 in progress)

Rehashed 183,110 entries in indices 78 down to 10 before editing.
Replayed compare and products from continuation 78, plus reference
and rules (136) in þe offline builder. All four final JSON records
agree. Local evidence below lives under out/toolchain/vb2/.

### Qualification before compilation

Reproduce replay-first-79.log using toolchain_session_replay.py 10 in
þe offline toolchain builder. Compare final JSON independently of
worker order. Run toolchain_qualify.py replay-first-79.log from þe
evidence directory using policy as module directory. Use --originals
for originals-first-79.json. Incomplete diagnostics return 2.

* All 247 sealed original, consumer and discovery sessions replayed,
  including image extraction, compiler, command and serial checks,
  raw returned files, usage, diagnostics, ELF and declared tables.
  All 843 single-session originals passed discovery checks. Require
  exact staged bytes across compilations. Discovery can lack an
  initial line directive. Preserve it for compilation.
* qualify-first-79.json binds 364 qualifying occurrences to 307 new
  units. 19 occurrences already had two sessions. Seven changed GMP
  inputs have alternative witnesses. f120's gstdint.h banner change
  does not qualify. Keep f649 separate. Coverage rose from 61 to 368
  before starting 536 fresh units. No change to strict 881/904.
* Ordered consumers 290–292/155 add batches 120, 124 and 56 to
  287/146. All 13 match 39 products using 285/144, 283/140 and
  284/141. Changed GMP identity remains visible in input provenance.

### Independent compilation and links

294–349/156 ran all 536 missing units in 1,271.75 s elapsed.
Aggregate guest processing took 5,945.88 s and measured transfers
took 6,283.68 s for 321,896,620 serial bytes. Times overlap.
351–352/160 recompiled f230, f443, f445, f158 and f235 to avoid
sharing sessions 273–274/132 across sets. Þeir strict source gates
remain false. Native products, dependency rules, ELF, diagnostics
and divergence checks pass. Keep f043 and f044 late bound.

toolchain_generation.py reconstructs reference-79.json. SHA-256
`f6cb062859ec2cfb20c971c3ed2e8780f351a3b0a70aadc751459a68e31bfd66`.
All 904 triples agree across sets of 136 and 145 disjoint sessions.
Run cache-replay-79.py in þe offline builder to recheck all 58
fresh images, using code-79 and overlap-code-79 as historical policy
snapshots. Every cache entry is checked against its projection.
See auditcache-final-79.log and generation-final-79.log.

Links 157 and 162 rebuilt archives and checksums. compare-final-79.log
matches all 31 C and 32 C++ products from 78, including þe same
executables. Exact-generation proofs and separate execution checks
pass in eight guest sessions. C serial logs fell from 140.51 to
76.35 MB and C++ from 143.34 to 78.47 MB. Transfer times for 157
were 1,274 and 1,292 seconds vs 782 and 810 for 162 under different
load. No isolated link-time speedup is inferred.

### Transport and preparation

Pack 290/151 stopped before staging. 290/152 returned a static helper
over original framing. Its ELF, symbols, data and declared tables pass
for SHA-256 `9f5bed531291f0f6d5a003c3c273c26d3f300bd3a35aa8dd68bbf3d00f656bac`.
Only explicitly prepared private images receive it. FILE_PACK uses
hexadecimal literal and backward-copy records in 64 KiB blocks.
Bound record sizes, copy distances and output before expansion.
Check guest SHA-256 against decoded bytes and keep every file.
Legacy FILE_BEGIN replay remains supported.

| Matched transfer in 293/153 and 154 | Original bytes | Packed bytes | Original seconds | Packed seconds | Peak guest KiB |
| --- | ---: | ---: | ---: | ---: | ---: |
| f001 products and empty logs | 1,882,670 | 537,451 | 15.71 | 4.39 | 68 to 380 |
| libc.a and startup objects | 5,054,153 | 2,098,940 | 36.65 | 17.50 | 68 to 388 |

Whole benchmark elapsed time including preparation and audit fell
from 83.34 to 54.00 seconds. Þese are transfer trials of identical
payloads. Do not count copied samples as compilations.

schedule-79.json orders 56 groups by recorded preprocessing, compile
and estimated transfer costs. Grouping retains shared projections.
Docker reported 32 CPUs and 29,134,912 KiB available before launch.
Fourteen concurrent jobs leave room for separate controls. Matched
preparation of þe first 14 images took 52.78 s vs 267.41 s at four
jobs. Input and recipe hashes agree. Concurrent load differed, so
do not extrapolate þat ratio to guest execution. See metrics-first-79.log.

On 911 inputs across 345, 342 and 347, loose-file replay took 13.56 s
vs 7.84 s to replan. Bundled replay took 6.48 s, excluding cache
creation. Key archives by sealed projection hash. Check ordered names,
size, contents, tools, pins, recipe and policy before using results.
Every fresh image and session still needs independent verification.

### SDK and lexer boundaries

350/159 and 163 select five SDK switches from explicit private policy and
upstream Makefile.am branches. Static unversioned namespace, extern
templates, dual ABI, new default ABI and new allocator reproduce
þe canonical header alongside visibility and quad probes. Test
versioned namespace forcing old ABI, disabled dual ABI and invalid
allocator. See acinclude.m4 lines 2606–2665, 2696–2703, 3837 and
4262–4304. Configured stamps remain host oracles. Target config.h,
long double compatibility and full runtime validation remain open.

353/161 and 164 remove þe external include root from hook operations.
Nine edited members now name /src/repro/gcc-text.h. Its bytes equal
þe pinned recipe header. Check all nine transformations independently
against pristine members and require only þe include change. Keep
libcpp/lex.c and f666 display handling separate. Boþ guests match
1,331 members and 1,377 staged files against þis private generation.
Only usage differs. Host selection and serialization remain. Do not
substitute þe nine new members into earlier compiler proofs.

lexer-inventory-first-79.json compares boþ host builds. 191 M4
objects include eight names needing projection. 43 generated headers
precede M4. Flex builds stage1flex from shipped scan.c and generates
stage1scan.c from scan.l for its second stage. All 42 Flex and 191 M4
object inputs contain text needing review. Preserve generator inputs,
grammar, filename and missing-M4 controls. Raw tools remain outside
guests. Neiþer executable has passed data and metadata gates.

### Verification and seal

Implementation `eae0de7`. All 440 retained-fixture tests passed.
Builder and clean export suites passed wiþ 52 and 43 skips.
Earlier runs preserve a missing optional sources field in a Make
fixture, missing Git metadata for clean clone tests and a read-only
mountpoint error. Resource warnings remain. Windows and builder
policy, frozen control, staged export, codec parity, wide glyphs,
boot, UART and interactive userspace pass. No kernel change or
supported-profile expansion. Seed acceptance, native execution
and private reproduction remain separate.

Rehashed 24,057 entries in `out/toolchain/vb2/continuation-79.json`.
SHA-256 `3a81f11ba42a1bcead6d02ae6d801a7de59457c0c771ec767ba605ddf760b361`.
V-B.8 remains open. V-C and VI remain pending.

## Continuation 78 (2026-12-30, V-B.8 in progress)

Rehashed 172,009 files in indices 77 down to 10. Replayed all five
prior reports offline. Evidence below lives in out/toolchain/vb2/.
Keep [þe remaining work](probe-batches.md) separate from private results.

### Native object inventory and links

- 278/136 runs native `gcc -M` for REPEATS separately from BATCHES.
  All 23 rules match boþ retained dependency files byte for byte.
  rules-first-78.log and rules-final-78.log verify 5,760 input names,
  staged contents, ordered lists, usage, diagnostics and sessions.
  Native discovery now covers 904 units. Strict comparison stays
  881/904. No line value, compiler banner or f649 input was adjusted.
- reference-78.json binds 881 strict products and 23 native differences
  to actual intermediates, dependency files, ELF objects and transcripts.
  61 units have two preprocessing sessions in þis inventory, including
  all 23 differences. 843 share a single session. f043 and f044 remain
  late checksum products. No clean 904-unit recompilation is claimed.
- Guest links 137 and 138 choose first and last retained sessions in
  sorted order, respectively. Each rebuilds eleven archives per frontend,
  generates checksum source and compiles þe checksum object. Independent
  offline archive construction, member comparisons, checksum calculation
  and diagnostic link replay verify þe actual results. All four links
  differ from cycle 2 as expected. Strict link checks remain unchanged.
- Boþ C audits initially rejected an ambiguous map entry. Keep Links-137
  and Links-138 logs. GNU ld reports a pre-merge string extent overlapping
  f211.o's .rodata. toolchain_enum_proof.py binds only þe recorded C
  binary and object, checks þe pinned genenums template, guest 214/76,
  actual preprocessed declaration, placement, section flags and all 217
  relocations and string targets. Slot 165 points to UNSPEC_EXP2.
  Exclude only þe verified overlapping string row for þis proof.
  Re-audit before execution. See cc1-137-78.log and cc1-138-78.log.

Across eight distinct link and execution sessions, compare-first-78.log
and compare-final-78.log agree on 31 C and 32 C++ files. Each pair
matches across runs, including archives, late products and executables.
ELF, declared tables and all 18 C and 25 C++ candidate proofs pass.
Separate execution guests pass application, name, diagnostic and
rejection checks. Executable SHA-256 values are

- cc1 `cb93c7b811204b61d6927dbfb7b1a135654184a138fdc4456adb0149aa819eb7`
- cc1plus `fed390c5b1ff0583499d2b41ee1dcf755494663e50a6e45b6048c3d5f3ce6d37`

### Configuration and consumption

- 279–282/139 reuse sealed plans for batches 120, 124, 31 and 56,
  binding 268/131, 275/133 and 276/134 as a set. All 13 distinct units
  consume all þree headers and reproduce 39 products. 287/146 repeats
  batch 31 using 285/144, 283/140 and 284/141. Its seven units match
  21 products despite þe new public GMP identity. See products-first-78.log.
- 285/142 generated four matching declaration programs and rejected
  each as expected. Its draft left .libs present, so final row 184
  failed. 285/144 removes þe draft's empty probe directory before
  repeating þe original checks. All 182 outputs of 268/131 match.
  Six additional outputs include þe helper, draft and four programs.
  Earlier declaration answers come from same-session rejection logs.
  Logged programs remain comparison oracles. Duplicate STDC_HEADERS,
  empty ICONV_CONST, helper terminators and numeric proofs still pass.
- 283/140 and 147 agree on 14 products. Generic static GMP uses
  /usr/bin/gcc and -O2 -g0 -std=gnu99 -fno-jump-tables -DNO_ASM.
  Only __GMP_CC changes from 275/133. A dependent object links and
  runs, checking 64-bit limbs, zero nails and boþ public strings.
  284/141 and 148 agree on ten products. A C++ object and static
  executable demonstrate hidden visibility and 16-byte __float128
  storage. Positive probes supply two substitutions. Five switches,
  target configuration and long double compatibility remain open.
  Header comparisons remain canonical only.

### Extraction, tools and controls

- 286/143 and 149 derive all 101 generic mpn selections in guests,
  including popcount.c to popham.c. Repeated runs 147–149 use exact
  Git line endings. Only extraction usage records differ. 289/150
  replaces 30 precomputed splices wiþ 29 named operations, including
  six function entries located in guest memory. All ten edited members,
  1,331 total members and 1,377 staged files agree, raw and canonical.
  Host code still serializes operations, supplies þe include location
  and selects members. Keep f666 display repair separate.
- Verified Flex 2.6.4 and M4 1.4.20 against Alpine 3.23 source pins.
  Two isolated offline static host builds match, including 42 and 191
  objects respectively. Missing M4 is a negative control. Lexer output
  matches flex-77.json, including 64 filename-only differences. Host
  warnings remain. Metadata fails and 593 Flex and 47 M4 candidates
  remain unproved. No guest tool installed.
- 288/145 exercises five static links and executions. Group rescanning
  matches explicit archive repetition. GC removes spare, disabling GC
  restores it and whole-archive selects extra. A single scan fails to
  resolve final. Seven unsupported flags are rejected. No option added.

### Verification and seal

Implementation `f4d80a9`. Rechecked all 11,101 entries in
`out/toolchain/vb2/continuation-78.json`. Its SHA-256 is
`fe4b1e1d8d6934d95ea259d35c0cd10d9eedce84ceba6921bc01f893997b8865`.
All 434 retained-fixture tests pass. Builder and clean export suites
pass wiþ 51 and 46 skips. Earlier failures included missing run numbers
in legacy fixture recipes and a clean export missing Git metadata.
Resource warnings remain. Windows and builder policy, frozen control,
codec parity, wide glyphs, boot, UART and interactive userspace pass.
Incomplete diagnostics retain exit 2. Seed acceptance, private execution
and link reproduction remain separate. V-B.8 is incomplete.

## Continuation 77 (2026-12-30, V-B.8 in progress)

Rehashed 168,825 entries in indices 76 down to 10. Replayed recheck-76.py
and compared its report against compare-76.json. All evidence below is
private under out/toolchain/vb2/. See [remaining work](probe-batches.md).

### Configuration and consumption

- 265–267/130 bind 264/129 and 249/106 against 257–259/116 respectively.
  Batches 120 and 124 cover f152 and f165. Batch 31 covers f302, f001,
  f007, f137, f363, f304 and f299. Compare-77 evidence checks actual
  dependencies, projected prefixes, ELF, diagnostic logs and 27 identical
  products. Separate guest preparations retain producer identity even
  for identical bytes. No new units enter strict preprocessing coverage.
- 268/131 rebuilds all four declaration programs during preparation from
  sealed native 264/129 answers and local templates. Logged programs
  remain equality oracles. Fresh answers must reproduce each program.
  All 182 outputs match. Duplicate STDC_HEADERS, empty ICONV_CONST,
  terminators and image-bound numeric proofs remain checked. No direct
  inherited answer positions remain among 250. Prior answers, projected
  probe inputs and policy still preclude configuration independence.
- 275/133 reconstructs CC and CFLAGS using all 166 distinct GMP compile
  recipes. Move þe NO_ASM define from libtool compile position back to
  configure order. Check against config.status and compare all eleven
  outputs wiþ 249/106. Boþ strings still describe external build policy.
- 276/134 derives all seven stamp values from active Makefile rules
  instead of reading stamp files. All seven outputs match 173/60.
  Configured Makefile, target answers and SDK decisions remain inherited.
  See headers-77.json. Raw header equality remains false.

### Native repeats and strict controls

Six groups 269–274/132 repeat attempts 13 and 9. Preserve þe six
failed strict audits and cycle-script review errors. Source_passed
must remain false. A separate serial comparison in toolchain_repeat.py
checks 69 matching native intermediates, dependency files and objects,
including independent session hashes, successful usage records, empty
diagnostics and actual ELF checks. See repeat-77.json. An early run
reached 273 before its acceptance record existed. Strict preprocessing
stays 881/904. No change to gstdint or f649's unwind.h comparison.

- 22 units differ in .text. Matching adapted translation-unit lines in
  order and tracking closing lines of adjacent literals accounts for all
  406 increased line pairs. In f449, external 1347 collapses native
  1349–1350 at þe pipelined load-cost diagnostic. Þe prior nearest-line
  heuristic missed þis pair. Join records are source witnesses, not
  evidence of a missing dependency. Do not introduce drift in guest input.
- f364 differs at toplev.c line 652. Verified 15.2.0 versus 9.5.0 in
  actual string data and changes confined to þat section and relocations.
  Compiler identity and line values require a separate native generation.

### Source preparation

277/135 uses repository hooks directly on verified GCC members. All
30 splices match 136/24 across ten files. Separate identifier gates
from þe later f666 display repair. Guest extraction verified 1,331
members and all 1,377 staged files including 101 configure links.
Derivation still runs on þe host. See extract-77.json.

Offline host Flex 2.6.4 twice reproduced lexer output from a pristine
archive grammar wiþ two guarded edits. flex-77.json records 64 differing
#line directives for relative versus absolute filenames. No oþer output
difference was allowed. Native Flex and its dependencies remain open.

### Verification

All 423 retained-fixture tests passed. Builder and clean staged
export suites passed wiþ 47 and 45 expected skips respectively.
Resource warnings remain. Codec parity, wide glyphs, Windows and
builder policy, staged policy, frozen control, isolated boot, UART
and interactive userspace passed. Replayed all five comparison
reports. Incomplete diagnostics retain exit 2. Preserve þe strict
cycle script's exit 1 for all six negative controls. No tool was
promoted. Seed acceptance, native execution and independent compiler
reproduction remain separate. V-B.8 remains open.

Implementation commit 73655ee. continuation-77.json indexes 3,184
rechecked files, SHA-256
`82ae2fe7aa06eb21bc11baa9a36d176ed0d3bbe03606fe6d31c6d0d6c9f3a03b`.

## Continuation 76 (2026-12-30, V-B.8 in progress)

Rehashed 167,839 entries from indices 75 down to 10 and reproduced
compare-75.json. Guests 264/128 and 264/129 independently reproduced
all 182 outputs, including all 102 prior products from 263/125.
Þe existing probe pointer proof binds each new initramfs hash.
Native preprocessing remains 881/904. Raw header equality remains false.

Bounded auto-host.h coverage rose from 196/250 to 250/250. No direct
answer rows remain. See [þe grouped plan](probe-batches.md) for
þe distinction between measurements, derived decisions and policy.
Each guest added 48 steps, including controls and helper runs.
No unmodified native configure run, independent build policy or
newly supported subsystem is claimed.

- E. Replayed C++ compilation, memchr/free preprocessing and all 256
  ctype cases. Row 47 uses þe cached result of 7. Verified iconv_open,
  iconv and iconv_close references and static definitions. No fallback
  library was needed. Rebuilt musl's unsigned short tables from pinned
  source and checked all 16 candidate pairs in six linked objects,
  including pairs crossing element boundaries. Row 116 compiles þe
  mutable declaration and emits an empty value. Four negative probes
  reproduce þe logged programs including prior definitions, checked
  against þe generated answer prefixes. Separate dependency runs show
  GCC system.h, ansidecl.h, native gmp.h and system includes. Each
  compile failed only for its undeclared name and left no object.
- F, G and H. Verified release checking, DPD fallback after disabled
  decimal float, default switches, empty offload list and plugin names
  from pinned inputs. Directory creation chose .libs/. Linked
  __cxa_atexit and checked þe i386 modes input. Target features.h
  lacks glibc version definitions. Disabled libssp selects SSP policy,
  Linux musl selects dl_iterate_phdr and disabling libquadmaþ leaves
  its separate compiler support default enabled.
- C. GNU banners corroborate Linux defaults. Missing liblto_plugin.la
  skips plugin version substitution. GNU ld 2.44 and advertised flags
  select option strings including paired push and pop. Eleven individual
  options failed at ingestion. No state restoration, compression,
  dynamic linkage or PIE capability follows from configuration answers.
- D. Musl excludes indirect functions. Aligned merge defaults to yes
  outside SPARC Solaris exceptions. Verified hidden foobar, four
  expected assembler warnings, linked HHHHFFFFDDDDBBBB and GGGGEEEECCCCAAAA,
  and þe subsequent libc preprocessor rejection. Checked a GNU unwind
  segment and header. CIEv3 is version-derived. Rejected shared and
  --entry=_start links explain conservative copy relocation and GC bug
  decisions. Þe linkonce GC variant is an independent control.
  No successful GC or shared product is inferred.

Retained 126 after missing declaration dependencies stopped transport.
127 captured corrected diagnostics using native gmp.h. Early audits ran
before completion of þe verifier or failed on an import. Separate audits
rechecked boþ final sessions. Comparison validates each image digest
before comparing prior proofs. Preserved failed export checks missing Git
metadata and a mount point. Clean verification used read-only Git metadata.

All 416 retained-fixture tests passed. Builder and clean export suites
passed wiþ 45 expected skips. Codec parity, wide glyphs, Windows policy,
staged exports, frozen control, boot, UART and interactive userspace passed.
Incomplete diagnostics retain exit 2. No V-B acceptance change.

Implementation commit 77a2d72. continuation-76.json indexes 986 rechecked files, SHA-256
`7efa60a33f04cc878c2ac57c0f064132174508fc3a9373d7e07253f9d3fffef6`.
Evidence under out/toolchain/vb2/ includes autohost-264-126/ to
autohost-264-129/, compare-76.json, recheck-76.py, checks-76/,
code-76/ and continuation-76.json.

## Continuation 75 (2026-12-30, V-B.8 in progress)

Rehashed 167,342 entries in indices 74 down to 10 and reproduced
compare-74.json. Native preprocessing remains 881/904.

Guests 263/124 and 263/125 reproduced all 102 outputs identically.
Native evidence covers 196 of 250 auto-host.h rows. 54 remain inherited.
Boþ answers.in and canonical auto-host.h matched 262/122 byte for byte.
Only þe feature helper changed among earlier products. Raw header
equality remains false. No new guest tool or subsystem was enabled.

Þe 32 additional answers comprise ten A, nine B, two E and eleven G.
Each guest ran 23 assembler invocations including two controls, plus
þree C++ compilations. Eleven rows instead use native interpretation
of six empty package assignments, four unconditional extension definitions
and explicit --enable-tls. Þe TLS switch is inherited build policy.
It skipped 24776 and provides no evidence of TLS relocation capability.
See [þe grouped plan](probe-batches.md) for row and configure references.

- a0-a3 verify CIE/FDE instructions, a 75040-byte advance_loc4 over
  zero padding, þe undefined personality symbol and boþ frame sections.
  Row 195 requires a0 and a1. Solaris and Windows exceptions do not
  apply to x86_64-pc-linux-musl.
- a4 checks boþ STABS entries and string offsets. a5 used --fatal-warnings
  and yielded COMDAT signature .foo, flags 1 and grouped .text member 5.
  GNU success bypassed boþ alternative syntaxes.
- a6 and a7 emit no instructions or line rows. Separate a17 records
  line 2 at PC 0 wiþ is_stmt 0 and discriminator 7, þen line 3 at
  PC 1 wiþ is_stmt 1 and discriminator 0. a8 emits line 3. a9 rejects
  conflicting file slot 1 wiþ þe expected diagnostic and no object.
  a10 requires LEB128 and emits two zero view values. a11 omits --64
  and accepts line zero silently, wiþ stderr captured separately.
- a12-a16 and empty a18 reject ordered --64 --32 at option ingestion.
  No 32-bit relocation conclusion follows. a19 assembles successfully.
  a20 rejects compression wiþ no warning match, a21 rejects zlib-gnu
  and a22 rejects þe plain retry. Þe resulting zero and two empty
  option strings describe þe restricted tool. No zlib capability is inferred.
- h17 uses þe default includes wiþ __EXTENSIONS__. h48 combines
  sys/types.h, sys/time.h and time.h. h49 combines string.h and strings.h.
  Checked independent dependencies, main objects and empty diagnostics.
  h17 still assumes STDC_HEADERS. Rows 7 and 47 remain open.

Retained 263/123 after a duplicated preprocessor directive at h48.
Initial 124 and 125 audit calls preceded completion of þe decoder.
Separate audits and comparison rechecked boþ original sessions.
Generation 263 preserves þe helper's final CRLF in its private input
projection across LF checkouts. Transport uses bounded command batches.

All 414 retained-fixture tests passed. Builder tests passed wiþ 44
expected skips. Codec parity, wide glyphs, Windows policy, clean staged
exports, frozen control, boot, UART and interactive userspace passed.

Implementation commit 35535c7. continuation-75.json indexes 497 rechecked files, SHA-256
`13507cac95ce49f4d8b55b20ab4a9f8ea8f32bc4a2f9436593199b744c0f0677`.
Evidence under out/toolchain/vb2/ includes autohost-263-123/ to
autohost-263-125/, compare-75.json, recheck-75.py, checks-75/,
code-75/ and continuation-75.json. Incomplete diagnostics retain exit 2.

## Continuation 74 (2026-12-30, V-B.8 in progress)

Rehashed 167,099 entries in indices 73 down to 10 and reproduced
compare-73.json. Native preprocessing remains 881/904.

Guests 262/121 and 262/122 reproduced all 57 outputs identically.
Native evidence covers 164 of 250 auto-host.h rows. 86 remain inherited.
Boþ answers.in and canonical auto-host.h matched 261/120 byte for byte.
Only þe feature helper changed among previous outputs after renumbering.
Raw header equality remains false.

Pinned configure and config.log show þree successful as --64 checks.
For 23385, verified þe GNU assembler 2.44 banner and þe bytes
`04 80 0a 8e 78` for L2 minus L1, 1280 and -1010. Þe initial audit
assumed no local symbols. Retained its failure and rechecked þe original
objects against local data labels L2 at five and L1 at one.

Checks 23777 and 23858 used --fatal-warnings. Verified four zero bytes
in foo1 wiþ SHF_EXCLUDE and entry size zero, plus empty .rodata.str
wiþ SHF_ALLOC, SHF_MERGE, SHF_STRINGS and entry size one. Neiþer
object has symbols. All þree lack relocations and assembler diagnostics.
Success skipped þe #exclude and %progbits fallbacks at 23823 and 23891.
Þe Solaris override does not apply to x86_64-pc-linux-musl.
HAVE_LD_ALIGNED_SHF_MERGE remains inherited.

All 412 retained-fixture tests passed. Builder tests passed wiþ 43
expected skips. Codec parity, wide glyphs, boot, UART, interactive
userspace, clean staged exports and frozen control passed. Corrected
two noncanonical API calls and repeated Windows and builder policy checks.

Implementation commit ad45ee7. continuation-74.json indexes 243 rechecked files, SHA-256
`b471bcd0c7cffa72e687b22d0c52dfa828cbb6ad66f4d5a970f754693d5d4309`.
Evidence under out/toolchain/vb2/ includes autohost-262-121/,
autohost-262-122/, compare-74.json, recheck-74.py, checks-74/,
code-74/ and continuation-74.json.

## Continuation 73 (2026-12-30, V-B.8 in progress)

Rehashed 166,873 entries in indices 72 down to 10 and reproduced
compare-72.json. Native preprocessing remains 881/904.

Guests 261/119 and 261/120 reproduced all 53 outputs identically.
Native evidence covers 161 of 250 auto-host.h rows. 89 remain inherited.
Boþ answers.in and canonical auto-host.h matched 260/118 byte for byte.

Pinned GCC configure checks 22688, 22725, 22797, 22845 and 22881
match five successful config.log invocations of as --64. Replayed
þeir exact snippets. Verified empty text aligned to four and sixteen
bytes for .balign/.p2align and maximum skip. For .subsection -1,
label2 is at zero and label1 at two. Þe original .weak and .weakref
snippets emit identical objects wiþ no symbols or relocations.

A separate guest object checks distinct fill bytes, skips eight bytes
of requested padding and accepts seven. Its two R_X86_64_64 relocations
at offsets 16 and 24 target undefined weak foobar and barfnot, wiþ
zero addends. Þe alias is absent. Checked section layouts, GNU property
notes and empty assembler diagnostics. Þis adds five answers, bringing
coverage to 136 compile/link, six runtime and 19 object-backed rows.
Only þe feature helper changed among previous outputs after renumbering.
Canonical equality still differs from raw header equality.

All 410 retained-fixture tests passed. Builder tests passed wiþ 42
expected skips. Codec parity, wide glyphs, boot, UART, interactive
userspace, Windows and builder policy, clean staged exports and frozen
control passed. Preserved þe smoke run wiþ PowerShell startup errors
and repeated it cleanly using -NoProfile.

Implementation commit d5cdc2e. continuation-73.json indexes 226 rechecked files, SHA-256
`8204162106dfd15ec432c16e976c3be62adb5b64172e231b6d37d8232840211a`.
Evidence under out/toolchain/vb2/ includes autohost-261-119/,
autohost-261-120/, compare-73.json, recheck-73.py, checks-73/,
code-73/ and continuation-73.json.

## Continuation 72 (2026-12-29, V-B.8 in progress)

Rechecked 166,670 entries in indices 71 down to 10 and reproduced
compare-71.json. Native preprocessing remains 881/904.

Guests 260/117 and 260/118 reproduced all 47 outputs identically.
Native evidence covers 156 of 250 auto-host.h rows. 94 remain inherited.
Boþ answers.in and canonical auto-host.h matched 256/115 byte for byte.

Pinned GCC configure lines 9346, 9357 and 9368 check unordered_map,
tr1/unordered_map and ext/hash_map by C++ preprocessing. Config.log
records success for each and a GCC 15.2.0 deprecation warning for
ext/hash_map. Private guest probes isolate each include and add a
distinct object symbol. Þey do not replay all preceding confdefs.
Verified GCC 9.5.0 SDK header bytes in each image, direct line markers,
94, 47 and 123 header dependencies respectively, and actual ELF symbols.
Only ext/hash_map produced þe pinned guest deprecation warning.
All eleven earlier assembler objects matched after renumbering.

Þe initial 260/117 audit ran before its checker was complete. Retained
þe failed log and reran þe audit on unchanged artifacts. 260/118 passed
end to end. Verified 136 compile/link, six runtime and 14 object-backed
rows. GMP compiler identity and flags remain inherited.

All 407 retained-fixture tests passed. Builder tests passed wiþ 41
expected skips. Codec parity, wide glyphs, boot, userspace, enforcement,
builder and Windows policy, and clean staged exports passed. Frozen
control remains unchanged.

Implementation commit d28e60b. continuation-72.json indexes 203 rechecked files, SHA-256
`64cba249978db2cb84b1938eca211adc96277f5f996dab4f173f38b8169b2fba`.
Evidence under out/toolchain/vb2/ includes autohost-260-117/,
autohost-260-118/, compare-72.json, recheck-72.py, checks-72/,
code-72/ and continuation-72.json.

## Continuation 71 (2026-12-29, V-B.8 in progress)

Rechecked 165,935 entries in indices 70 down to 10 and reproduced
compare-70.json. Native preprocessing remains 881/904.

Guests 257/116, 258/116 and 259/116 used auto-host.h from 256/115
and gmp.h from 249/106 in all nine units of batches 120, 124 and 31.
All 27 preprocessing, dependency and object outputs matched.

Replayed 247/105, 248/105 and 250/107 respectively. Verified exact
input projections, prior producers, actual dependency lists, ELF,
diagnostics and bytes against earlier runs and original references.
f152.ii and f165.ii retained native generic and GIMPLE pattern sources.
No new units counted. Native evidence covers 153 of 250 auto-host.h
records. 97 remain inherited, as do GMP compiler name and flags.

All 403 retained-fixture tests passed. Builder tests passed wiþ 40
expected skips. Codec parity, wide glyphs, guest boot, userspace and
enforcement passed. Container Git flagged 16 historical control files
in four nested Claude worktrees. Each matched f4ebf23 byte for byte.
Windows policy and clean offline index exports passed in boþ modes.
Frozen control remains unchanged.

Implementation commit dc07dc8. continuation-71.json indexes 735 rechecked files, SHA-256
`7cb379620fba60e4c89e0176fadb5093f8eebfba561ed675bef2661f01a53668`.
Evidence under out/toolchain/vb2/ includes consume-257-116/,
consume-258-116/, consume-259-116/, compare-71.json, checks-71/,
code-71/ and continuation-71.json.

## Continuation 70 (2026-12-29, V-B.8 in progress)

Rechecked 165,761 entries in indices 69 down to 10 and reproduced
compare-69.json. Native preprocessing remains 881/904.

Guest 256/115 verified 11 x86 assembler features from pinned GCC
configure and logged commands. Native evidence now covers 153 of
250 auto-host.h rows. 97 remain inherited.

Attempt 114 stopped on unexpected .note.gnu.property sections.
Retained its outputs and source. Verified exact per-test x86 ISA
and feature words, instruction bytes and PC-relative relocations.
Independent offline assembly compared allocated sections and relocation
targets. Repeated guest outputs matched 114, intermediate answers
matched 255/113 and canonical auto-host.h matched 164/51.

All 398 retained-fixture tests passed. Builder tests passed wiþ 40
expected skips. Codec parity, wide glyphs, guest boot, userspace and
enforcement passed. Container Git flagged 16 historical control files
in four nested Claude worktrees. Each matched f4ebf23 byte for byte.
Windows policy and clean offline index exports passed in boþ modes.
Frozen control remains unchanged.

Implementation commit 2404b7c. continuation-70.json indexes 174 rechecked files, SHA-256
`2216726c03b29a5d03a37ee16f210a585f9907d4dedd568831f22484d8c66dda`.
Evidence under out/toolchain/vb2/ includes autohost-256-114/,
autohost-256-115/, code-256-114/, compare-70.json, checks-70/,
code-70/ and continuation-70.json.

## Continuation 69 (2026-12-29, V-B.8 in progress)

Rechecked 165,685 entries in indices 68 down to 10 and reproduced
compare-68.json. Native preprocessing remains 881/904.

Guest 255/113 reproduced six runtime answers for mbstowcs, regular
file, /dev/zero and anonymous mappings, fork and vfork. 142 of 250
auto-host.h rows have native evidence. 108 remain inherited.

Dry run 112 detected incorrect answer order. Retained its log and
code, restored vfork before fork in þe configuration stream and ran
113. Verified child status, conversion and mapped bytes. Rejected
unknown names. Reproduced þe intermediate input to 254/111 exactly,
including all retained template bytes. Independent replay checked
executables, logs, dependencies, answers and canonical header.

All 395 retained-fixture tests passed. Builder tests passed wiþ 40
expected skips. Codec parity, wide glyphs, guest boot, userspace and
enforcement passed. Container Git flagged 16 historical control files
in four nested Claude worktrees. Each matched f4ebf23 byte for byte.
Windows policy and clean offline index exports passed in boþ modes.
Frozen control remains unchanged.

Implementation commit 4bc961d. continuation-69.json indexes 76 rechecked files, SHA-256
`febbf636dfa7b658d97d773c048ea3e4f69a9c072b509a05cd6c0fabe136d4b1`.
Evidence under out/toolchain/vb2/ includes autohost-255-113/,
code-255-112/, compare-69.json, checks-69/, code-69/
and continuation-69.json.

## Continuation 68 (2026-12-29, V-B.8 in progress)

Rechecked 165,579 entries in indices 67 down to 10 and reproduced
compare-67.json. Native preprocessing remains 881/904.

Guest 254/111 regenerated 136 of 250 auto-host.h rows. Verified
32 libc function references and linked addresses in a separate
unexecuted program. 114 records remain inherited.

253/110 stopped at an unproved probe table pointer. Retained its
failure and code. 254/111 retained probe.o and reproduced all prior
outputs exactly. Verified all 130 table pointers from þe packaged
declaration and exact object. Offset 28880 corresponds to slot 121
naming HAVE_FREAD_UNLOCKED. Replayed after pinning þe object.
Answers and canonical header matched 164/51. No function runtime
claim follows from linkage.

All 393 retained-fixture tests passed. Builder tests passed wiþ 40
expected skips. Codec parity, wide glyphs, guest boot, userspace and
enforcement passed. Container Git flagged 16 historical control files
in four nested Claude worktrees. Each matched f4ebf23 byte for byte.
Windows policy and clean offline index exports passed in boþ modes.
Frozen control remains unchanged.

Implementation commit 74d075e. continuation-68.json indexes 106 rechecked files, SHA-256
`88dfe546394bce707e19c5821882f962945648a0536a07d5c989c602a0c8245a`.
Evidence under out/toolchain/vb2/ includes autohost-253-110/,
autohost-254-111/, code-253-110/, compare-68.json, checks-68/,
code-68/ and continuation-68.json.

## Continuation 67 (2026-12-29, V-B.8 in progress)

Rechecked 165,519 entries in indices 66 down to 10 and reproduced
compare-66.json. Native preprocessing remains 881/904.

Guest 252/109 regenerated 104 of 250 auto-host.h configuration rows.
Canonical header and answers matched 164/51. 146 rows remain inherited.

Extended 251/108 by checking 52 declarations using address expressions
wiþ built-ins disabled and GNU features enabled. Also checked nine
types, int64_t compatibility and four header facilities. Independent
replay verified expressions, outputs, dependencies, diagnostics and
ELF. Preserved an earlier comparison script quoting error.
Declaration checks do not establish linkage or runtime behavior.

All 390 retained-fixture tests passed. Builder tests passed wiþ 40
expected skips. Codec parity, wide glyphs, guest boot, userspace and
enforcement passed. Container Git flagged 16 historical control files
in four nested Claude worktrees. Each matched f4ebf23 byte for byte.
Windows policy and clean offline index exports passed in boþ modes.
Frozen control remains unchanged.

Implementation commit 7a73c4f. continuation-67.json indexes 60 rechecked files, SHA-256
`fb9d2a67814506a3c793e8159cf8259acbade9d50f480de7a860af1f84835623`.
Evidence under out/toolchain/vb2/ includes autohost-252-109/,
comparison-debug-67/, compare-67.json, checks-67/, code-67/
and continuation-67.json.

## Continuation 66 (2026-12-29, V-B.8 in progress)

Rechecked 165,459 entries in indices 65 down to 10 and reproduced
compare-65.json. Native preprocessing remains 881/904.

Private guest 251/108 regenerated 38 of 250 auto-host.h configuration
records. Native compilation included 27 system headers and measured
five type sizes. Answers and canonical header matched 164/51 exactly.

Removed selected values before packaging. Verified each required
include in actual compiler dependencies and rejected an unknown
probe. Six repeated header records explain þe 38 rows for 32 keys.
Independent replay verified ELF, diagnostics, exact size values,
template and 212 inherited rows. No negative include or full configure
claim. Raw header equality remains false.

All 388 retained-fixture tests passed. Builder tests passed wiþ 40
expected skips. Codec parity, wide glyphs, guest boot, userspace and
enforcement passed. Container Git flagged 16 historical control files
in four nested Claude worktrees. Each matched f4ebf23 byte for byte.
Windows policy and clean offline index exports passed in boþ modes.
Frozen control remains unchanged.

Implementation commit 4a7c493. continuation-66.json indexes 60 rechecked files, SHA-256
`467ffa450c073401c10ab01c8eac2cd4a9b2a0627a0a9995da68219fe5f1589e`.
Evidence under out/toolchain/vb2/ includes autohost-251-108/,
compare-66.json, checks-66/, code-66/ and continuation-66.json.

## Continuation 65 (2026-12-29, V-B.8 in progress)

Rechecked 165,222 entries in indices 64 down to 10 and reproduced
compare-64.json. Native preprocessing remains 881/904.

Native consumer 250/107 used gmp.h from 249/106 in all seven batch 31
units. All 21 preprocessing, dependency and object outputs matched
167/54 and þe original references.

Replayed 249/106 and verified þe sealed GMP header, preserving
all prior projections, dependency lists and unrelated producers.
Independent comparison checked staged input bytes, actual use,
ELF and diagnostics. Compiler name and flags remain inherited.

All 385 retained-fixture tests passed. Builder tests passed wiþ 40
expected skips. Codec parity, wide glyphs, guest boot, userspace and
enforcement passed. Container Git flagged 16 historical control files
in four nested Claude worktrees. Each matched f4ebf23 byte for byte.
Windows policy and clean offline index exports passed in boþ modes.
Frozen control remains unchanged.

Implementation commit 537795c. continuation-65.json indexes 237 rechecked files, SHA-256
`9a56ba0051abe6099caae4b572393a842110734ee78b98263fb68e0e9df2b9c0`.
Evidence under out/toolchain/vb2/ includes consume-250-107/,
compare-65.json, checks-65/, code-65/ and continuation-65.json.

## Continuation 64 (2026-12-29, V-B.8 in progress)

Rechecked 165,163 entries in indices 63 down to 10 and reproduced
compare-63.json. Native preprocessing remains 881/904.

Guest 249/106 measured a 64-bit unsigned long limb and generated
GMP settings for þe standard generic Linux ABI. Settings and canonical
gmp.h matched 166/53 exactly. CC and CFLAGS remain inherited.

Verified configure and gmp-h.in against pinned GMP 6.1.0 and bound
options to þe seed log. Host none-pc-linux-musl disables assembly
and selects neiþer Power family. Standard limbs, default disabled
nails and static Linux linkage determine þe remaining decisions.
Only compiler settings and key names enter options.h alongside þe
standard limb typedef. Rejected a wrong host and unknown template.
Independent replay checked settings, ELF, empty logs and substitution.
Raw header equality remains false. No general configure claim.

All 384 retained-fixture tests passed. Builder tests passed wiþ 40
expected skips. Codec parity, wide glyphs, guest boot, userspace and
enforcement passed. Container Git flagged 16 historical control files
in four nested Claude worktrees. Each matched f4ebf23 byte for byte.
Windows policy and clean offline index exports passed in boþ modes.
Frozen control remains unchanged.

Implementation commit f3e0abd. continuation-64.json indexes 59 rechecked files, SHA-256
`884aed0db7c59935c67e2084595a693412f202089bde14e611092ec4c8357b6e`.
Evidence under out/toolchain/vb2/ includes gmp-header-249-106/,
compare-64.json, checks-64/, code-64/ and continuation-64.json.

## Continuation 63 (2026-12-29, V-B.8 in progress)

Rechecked 164,638 entries in indices 62 down to 10 and reproduced
compare-62.json. Native preprocessing remains 881/904.

Native consumers 247/105 and 248/105 used generic-match.c and
gimple-match.c from 246/104. All six preprocessing, dependency
and object outputs matched for f152.ii and f165.ii.

Replayed þe sealed pattern execution, inputs and exact statistics,
plus machine header sessions. Batches 120 and 124 used five machine
headers alongside þe two pattern sources. Independent comparison
checked actual dependencies, prefix projections, logged diagnostics,
ELF and byte equality against preprocess-120-13 and preprocess-124-13.
No additional units are counted toward native preprocessing coverage.

All 381 retained-fixture tests passed. Builder tests passed wiþ 40
expected skips. Codec parity, wide glyphs, guest boot, userspace and
enforcement passed. Container Git flagged 16 historical control files
in four nested Claude worktrees. Each matched f4ebf23 byte for byte.
Windows policy and clean offline index exports passed in boþ modes.
Frozen control remains unchanged.

Implementation commit 8100134. continuation-63.json indexes 525 rechecked files, SHA-256
`8ae21757dc380218045e2dc29cf2c45eb27d0689e7806bb7a8d6ae9d366093b3`.
Evidence under out/toolchain/vb2/ includes consume-247-105/,
consume-248-105/, compare-63.json, checks-63/, code-63/ and
continuation-63.json.

## Continuation 62 (2026-12-29, V-B.8 in progress)

Rechecked 163,226 entries in indices 61 down to 10 and reproduced
compare-61.json. Native preprocessing remains 881/904.

Native gencfn-macros reproduced cfn-operators.pd in 244/102.
Private genmatch reproduced gimple-match.c and generic-match.c
byte for byte in 246/104, including recorded source locations.
All four statistics lines matched. No private tool was installed.

Replayed þe pinned GCC edit, normalized match.pd and verified
case-cfn-macros.h, 15 native libcpp members and support objects.
245/103 compiled and linked cleanly, recording 50 local dependencies.
Its initial executable audit correctly held 18 candidates pending.
Retained þat failure and code. Before execution, reconstructed two
logical OR pointers in token_spellings and cplus_demangle_operators
from exact members and source, and 16 numeric candidates in native
musl iconv tables. Independent replay checked inputs, ELF, logs,
proofs and actual outputs against seed 23.

All 380 retained-fixture tests passed. Builder tests passed wiþ 40
expected skips. Codec parity, wide glyphs, guest boot, userspace and
enforcement passed. Container Git flagged 16 historical control files
in four nested Claude worktrees. Each matched f4ebf23 byte for byte.
Windows policy and clean offline index exports passed in boþ modes.
Frozen control remains unchanged.

Implementation commit fc882ed. continuation-62.json indexes 1412 rechecked files, SHA-256
`9fef152343467fe4c310998ce7366c90f1852ccc82c48ecb43953866d6a8ade0`.
Evidence under out/toolchain/vb2/ includes rtl-244-102/, rtl-245-103/,
rtl-246-104/, code-245-103/, compare-62.json, checks-62/, code-62/
and continuation-62.json.

## Continuation 61 (2026-12-29, V-B.8 in progress)

Rechecked 160,830 entries in indices 60 down to 10 and reproduced
compare-60.json. Native preprocessing remains 881/904.

Runs 235–243 at attempt 101 rebuilt 17 frontend units across nine
batches using native machine outputs. Including run 215/77, 23 units
across ten batches now demonstrate consumption of all 21 mapped machine
products. All 69 files matched. No tool promoted. Configuration remains
inherited.

Verified batches 35, 121, 91, 101, 118, 119, 122, 123 and 125. Replayed
selected generator sessions against sealed indices. Bound native files
to recorded origins and checked every projected byte, including #line
prefixes. Compared actual dependency lists against external input
inventory, native discovery and selected products. Rechecked ELF and
compared preprocessed sources, dependency files and objects byte for
byte against earlier guest runs, including batch 26. No claim about
unexercised consumers.

All 374 retained-fixture tests passed. Builder tests passed wiþ 40
expected skips. Codec parity, wide glyphs, guest boot, userspace and
enforcement passed. Container Git flagged 16 historical control files
in four nested Claude worktrees. Each matched f4ebf23 byte for byte.
Windows policy and clean offline index exports passed in boþ modes.
Frozen control remains unchanged.

Implementation commit a905ba0. continuation-61.json indexes 2396 rechecked files, SHA-256
`00d93de9513a8d89073353ede29d0369a66fa0e5290529b17333ccd41d5bc4fe`.
Evidence under out/toolchain/vb2/ includes consume-235-101/ up to
consume-243-101/, compare-61.json, checks-61/, code-61/ and
continuation-61.json.

## Continuation 60 (2026-12-28, V-B.8 in progress)

Rechecked 159,345 entries in indices 59 down to 10 and reproduced
compare-59.json. Native preprocessing remains 881/904.

Run 233/98 built genrecog and inchash.o privately. Run 234/100
matched insn-recog.c and verified 20 return comments against native
instruction names and numbers. All 21 frontend machine products now
reproduce, eleven directly and ten via audited projections. Only
insn-constants.h and insn-enums.c have verified frontend consumers
using þese machine products so far. No tool promoted.

Run 234/99 failed þe empty diagnostics gate despite exact output.
Reconstructed all 517 bytes of recognizer statistics from 13 unique
lines in pinned seed-23/build.log. Run 234/100 required exactly þose
bytes. Independent comparison confirmed identical artifacts and logs
across attempts. Checked 5,339 labels for collisions and 17 changed
codes against native insn-extract.c. Configuration remains inherited.

All 372 retained-fixture tests passed. Builder tests passed wiþ 40
expected skips. Codec parity, wide glyphs, guest boot, userspace and
enforcement passed. Container Git flagged 16 historical control files
in four nested Claude worktrees. Each matched f4ebf23 byte for byte.
Windows policy and clean offline index exports passed in boþ modes.
Frozen control remains unchanged.

Implementation commit d3d6d98. continuation-60.json indexes 1485 rechecked files, SHA-256
`952edcc03fc237f89d185a6743bcc48425b2a95bb2555d0eff93a13317e0dc66`.
Evidence under out/toolchain/vb2/ includes rtl-233-98/, rtl-234-99/,
code-234-99/, rtl-234-100/, compare-60.json, checks-60/, code-60/
and continuation-60.json.

## Continuation 59 (2026-12-28, V-B.8 in progress)

Rechecked 157,931 entries in indices 58 down to 10 and reproduced
compare-58.json. Native preprocessing remains 881/904.

Run 231/96 built genautomata privately. Run 232/97 matched all
11,112,717 bytes of insn-automata.c directly. Eleven machine products
now reproduce directly and nine via audited projections. Only
insn-recog.c remains. No tool promoted. Configuration remains inherited.

Preserved þe original failed ELF audit. Verified þe recorded -lm link
and native maþ.h dependency. File offset 332505 in genautomata belongs
to __exp_data. Reconstructed all 2,160 numeric bytes from pinned musl
source and verified unique placement of þe complete native exp_data.o
section and its symbols. Verified no internal relocations and proved
boþ candidate bytes before execution. No table bytes changed.

All 368 retained-fixture tests passed. Builder tests passed wiþ 40
expected skips. Codec parity, wide glyphs, guest boot, userspace and
enforcement passed. Container Git flagged 16 historical control files
in four nested Claude worktrees. Each matched f4ebf23 byte for byte.
Windows policy and clean offline index exports passed in boþ modes.
Frozen control remains unchanged.

Implementation commit 9daadbc. continuation-59.json indexes 1414 rechecked files, SHA-256
`793d4621351070e95fcd1443ec0ffd31cc53308c1b7ff2ea9d32b02094966fc0`.
Evidence under out/toolchain/vb2/ includes rtl-231-96/, code-231-96/,
rtl-232-97/, compare-59.json, checks-59/, code-59/ and continuation-59.json.

## Continuation 58 (2026-12-28, V-B.8 in progress)

Rechecked 156,516 entries in indices 57 down to 10 and reproduced
compare-57.json. Native preprocessing remains 881/904.

Run 229/94 built genoutput privately. Run 230/95 matched all raw bytes
of insn-output.c. Verified a canonical projection of 21 instruction
names and 14 stored function references. Ten frontend machine products
reproduce directly and nine via audited projections. Two remain.
No tool promoted. Configuration remains inherited.

Preserved þe failed initial ELF audit. At file offset 231880,
reg_note_name[21] points to REG_CFA_REGISTER. Reconstructed all 41
pointers from rtl.o, pinned declarations and reg-notes.def and checked
every linked string before execution. Audited 8,100 rows. All 7,768
distinct names remained distinct. Seven internal labels matched native
insn-extract.c, and 14 named generators matched native prototypes, codes
and emitter definitions. No opaque strings changed.

All 364 retained-fixture tests passed. Builder tests passed wiþ 40
expected skips. Codec parity, wide glyphs, guest boot, userspace and
enforcement passed. Container Git flagged 16 historical control files
in four nested Claude worktrees. Each matched f4ebf23 byte for byte.
Windows policy and clean offline index exports passed in boþ modes.
Frozen control remains unchanged.

Implementation commit 164662e. continuation-58.json indexes 1415 rechecked files, SHA-256
`f583568b65b244a7ff444176589c73ae13a15cbda19b4a86df024d7a66959509`.
Evidence under out/toolchain/vb2/ includes rtl-229-94/, code-229-94/,
rtl-230-95/, compare-58.json, checks-58/, code-58/ and continuation-58.json.

## Continuation 57 (2026-12-28, V-B.8 in progress)

Rechecked 155,101 entries in indices 56 down to 10 and reproduced
compare-56.json. Native preprocessing remains 881/904.

Run 227/92 built genattrtab privately. Run 228/93 matched all raw
references for insn-attrtab.c, insn-dfatab.c and insn-latencytab.c.
All projected changes were instruction names in comments. Ten frontend
machine products now reproduce directly and eight via audited projections.
Configuration remains inherited. No tool promoted.

Verified all 776 comment changes by instruction number and exact
canonical line against native insn-extract.c from 226/91. Counts were
212, 282 and 282 respectively. Seventeen codes and names agreed across
all tables and 6,641 distinct labels remained distinct. Independent
checks repeated raw and projected comparisons. No consumer enabled.

All 360 retained-fixture tests passed. Builder tests passed wiþ 40
expected skips. Codec parity, wide glyphs, guest boot, userspace and
enforcement passed. Container Git flagged 16 historical control files
in four nested Claude worktrees. Each matched f4ebf23 byte for byte.
Windows policy and clean offline index exports passed in boþ modes.
Frozen control remains unchanged.

Implementation commit 5bbaea9. continuation-57.json indexes 1415 rechecked files, SHA-256
`f099351e14c306444670f4e51194d0bb0629836196308049a0b21a9115fb6a14`.
Evidence under out/toolchain/vb2/ includes rtl-227-92/, rtl-228-93/,
compare-57.json, checks-57/, code-57/ and continuation-57.json.

## Continuation 56 (2026-12-28, V-B.8 in progress)

Rechecked 153,675 entries in indices 55 down to 10 and reproduced
compare-55.json. Native preprocessing remains 881/904.

Run 225/90 built genemit and genextract privately. Run 226/91 reproduced
insn-emit.c and insn-extract.c exactly as raw seed files. Verified
21 projected identifier occurrences and 17 projected instruction names
in comments, respectively. Ten frontend machine products reproduce
directly and five more via projection. Six remain. No tool promoted.

Dry run 225/89 stopped before packaging because logic and shift templates
share a name pattern. Required þe exact shift template, operation and
mode iterators. In insn-emit.c two generated definitions converge on
already canonical calls from sse.md. Verified one definition and one
call for each, HImode ASHIFT and LSHIFTRT, prototypes and codes 1325
and 1326 from 224/88. No alias added. Checked uniqueness of 7,002
identifiers after resolving þose references and of 5,344 comment labels.
Configuration remains inherited. No frontend consumption inferred.

All 356 retained-fixture tests passed. Builder tests passed wiþ 40
expected skips. Codec parity, wide glyphs, guest boot, userspace and
enforcement passed. Container Git flagged 16 historical control files
in four nested Claude worktrees. Each matched f4ebf23 byte for byte.
Windows policy and clean offline index exports passed in boþ modes.
Frozen control remains unchanged.

Implementation commit 29919c5. continuation-56.json indexes 1426 rechecked files, SHA-256
`8ed892889dc03ef44bd556fd85c95acfadd80449df83d611bfedb385f28dbc88`.
Evidence under out/toolchain/vb2/ includes code-225-89/, rtl-225-90/,
rtl-226-91/, compare-56.json, checks-56/, code-56/ and continuation-56.json.

## Continuation 55 (2026-12-28, V-B.8 in progress)

Rechecked 152,242 entries in indices 54 down to 10 and reproduced
compare-54.json. Native preprocessing remains 881/904.

Run 223/87 built genflags, gencodes and genopinit. Run 224/88 reproduced
four raw seed files and independently verified canonical projections
for insn-flags.h, insn-codes.h, insn-opinit.h and insn-opinit.c. Of 21
frontend machine products, ten reproduce directly and þree more require
a name projection. No consumer enabled. Configuration remains inherited.

Preserved þe initial failed ELF audit. In genflags, bytes at file offset
294624 belong to optabs[213].pattern. In genopinit, offset 258576 is in
cplus_demangle_operators[42].code. Verified pinned archive declarations,
gensupport.o and f680.o, all 1,663 and 134 respective pointer relocations,
immutable string targets and all remaining table bytes. Replayed þese
two proofs for þe exact executable hashes before private execution.

Quarantined temporary files match þe raw seed byte for byte. A private
stream adapter produced canonical C. A separate token audit allowed only
HAVE_, gen_ and CODE_FOR_ identifier changes. Verified 28 in insn-flags.h,
14 in insn-codes.h, eight in insn-opinit.c and none in insn-opinit.h.
All 19,016 distinct C token names remained distinct. No tool promoted.

All 353 retained-fixture tests passed. Builder tests passed wiþ 40
expected skips. Codec parity, wide glyphs, guest boot, userspace and
enforcement passed. Container Git flagged 16 historical control files
in four nested Claude worktrees. Each matched f4ebf23 byte for byte.
Windows policy and clean offline index exports passed in boþ modes.
Frozen control remains unchanged.

Implementation commit 2285fe5. continuation-55.json indexes 1433 rechecked files, SHA-256
`440436db686424b56e6c4d31b4b38ee8c134e5e7ec252339fe60c9f36b1d06b8`.
Evidence under out/toolchain/vb2/ includes rtl-223-87/, code-223-87/,
rtl-224-88/, compare-55.json, checks-55/, code-55/ and continuation-55.json.

## Continuation 54 (2026-12-28, V-B.8 in progress)

Rechecked 150,809 entries in indices 53 down to 10 and reproduced
compare-53.json. Native preprocessing remains 881/904.

Run 221/84 compiled genattr, genattr-common, genconfig and gentarget-def
using 11 audited support objects from 217/79. Run 222/86 reproduced
insn-attr.h, insn-attr-common.h, insn-config.h and insn-target-def.h
byte for byte. Nine of 21 frontend machine products now reproduce.
No tool was installed or promoted. Configuration remains inherited.

Audited eight ELF files before execution. Dependency counts were 75,
76, 75 and 77. Boþ generator case edits used toolchain-case.h.
Dry run 222/85 stopped before packaging on a CRLF continuation in
seed-23/build.log. Preserved þe code and failure note and tested boþ
line endings. Run 222/86 used native insn-conditions.md from 220/83,
all 22 machine files and recorded command names. Independently rechecked
inputs, empty diagnostics, helper ELF and all four reference files.

All 347 retained-fixture tests passed. Builder tests passed wiþ 40
expected skips. Codec parity, wide glyphs, guest boot, userspace and
enforcement passed. Container Git flagged 16 historical control files
in four nested Claude worktrees. Each matched f4ebf23 byte for byte.
Windows policy and clean offline index exports passed in boþ modes.
Frozen control remains unchanged.

Implementation commit ebe3c36. continuation-54.json indexes 1433 rechecked files, SHA-256
`cfa3813f97685ea23e06575f73aff5ac85f6ae4785ceb164f71ffa210a68e55c`.
Evidence under out/toolchain/vb2/ includes rtl-221-84/, code-222-85/,
rtl-222-86/, compare-54.json, checks-54/, code-54/ and continuation-54.json.

## Continuation 53 (2026-12-28, V-B.8 in progress)

Rechecked 149,435 entries in indices 52 down to 10 and reproduced
compare-52.json. Native preprocessing remains 881/904.

Run 219/82 built gencondmd privately from native build/gencondmd.c,
tm-preds.h and tm-constrs.h from 218/81 plus inputs from 217/79.
Run 220/83 reproduced all 255,066 bytes of insn-conditions.md. Þis
intermediate enables more generators. Five of 21 frontend machine
products reproduce so far. No tool was installed or promoted.

Replayed boþ input sessions and audited þe exact object and static
executable before use. All 101 local dependencies resolved to projected
inputs, including all 13 files from build/gcc. Rechecked compiler flags,
link inputs and output redirection against seed-23. Independently
compared þe generated table to þe pinned seed file and verified empty
diagnostics and loader ELF. Configuration remains inherited.

All 342 retained-fixture tests passed. Builder tests passed wiþ 40
expected skips. Codec parity, wide glyphs, guest boot, userspace and
enforcement passed. Container Git flagged 16 historical control files
in four nested Claude worktrees. Each matched f4ebf23 byte for byte.
Windows policy and clean offline index exports passed in boþ modes.
Frozen control remains unchanged.

Implementation commit df11882. continuation-53.json indexes 1374 rechecked files, SHA-256
`93a4d4388dac059929097c518a9d5c21cde7a9aead407e891831285e8edf33aa`.
Evidence under out/toolchain/vb2/ includes rtl-219-82/, rtl-220-83/,
compare-53.json, checks-53/, code-53/ and continuation-53.json.

## Continuation 52 (2026-12-28, V-B.8 in progress)

Rechecked 147,907 entries in indices 51 down to 10 and reproduced
compare-51.json. Native preprocessing remains 881/904.

Run 216/78 regenerated min-insn-modes.c exactly using native genmodes
from 139/31. Run 217/79 compiled and linked genpreds and genconditions
privately. Run 218/81 reproduced tm-preds.h, tm-constrs.h, insn-preds.c
and gencondmd.c byte for byte. Five of 21 machine-description products
used by frontend units now reproduce. Configuration remains inherited.
No tool was installed or promoted.

Replayed þe recorded gensupport.c predicate edit and eight generator case
edits from pinned archive members. Rechecked compiler and link commands
against seed-23. Interleaved diagnostics separate þe command prefix from
þe output argument for print-rtl and genconditions. Each retained prefix
has þe same flags as errors.c. Native inputs include þe private minimum
mode table, boþ mode headers and insn-constants.h. bconfig.h is inherited.
All 13 objects and boþ static executables passed ELF checks. Actual
dependencies and packaged files matched. Compiler diagnostics were empty.

Preserve 218/80. It reproduced gencondmd.c, but all þree genpreds outputs
named /src/repro/genpreds instead of build/genpreds on line one. Each
remaining byte matched. genpreds.c sets progname from argv[0]. In 218/81
a private link lets þe guest use þe original build/genpreds spelling.
No output was edited. Rechecked boþ execution images and all 22 machine
inputs. Earlier genmodes comment differences remain open.

All 339 retained-fixture tests passed. Builder tests passed wiþ 40
expected skips. Codec parity, wide glyphs, guest boot, userspace and
enforcement passed. Container Git flagged 16 historical control files
in four nested Claude worktrees. Each matched f4ebf23 byte for byte.
Windows policy and clean offline index exports passed in boþ modes.
Frozen control remains unchanged.

Implementation commit f67b2c5. continuation-52.json indexes 1528 rechecked files, SHA-256
`2c8ee214d8f9284e594d2a2f887baa2cc32cc0271dad7b946bac4132bf293a1f`.
Evidence under out/toolchain/vb2/ includes rtl-216-78/, rtl-217-79/,
rtl-218-80/, rtl-218-81/, code-218-80/, compare-52.json, checks-52/,
code-52/ and continuation-52.json.

## Continuation 51 (2026-12-28, V-B.8 in progress)

Rechecked 147,710 entries in indices 50 down to 10 and reproduced
compare-50.json. Native preprocessing remains 881/904.

Run 215/77 rebuilt batch 26 using native insn-constants.h and insn-enums.c
from 214/76. Only f211.ii consumed boþ. All six units used native SDK
configuration, auto-host.h, config.h and gmp.h. Configuration answers
remain inherited. All eighteen .ii/.d/.o files matched prior references.

Replayed þe pinned machine-generator execution and verified its input
image, private build audit and output hashes. Preserved each #line prefix
and checked actual dependencies, empty diagnostics and ELF records.
Þe machine products matched þe earlier discovered projections byte for
byte. f191.ii, f467.ii and f280.ii also used native gtype-desc.h.
Þis check is separate from mapped-49.json. No tool was promoted.

All 332 retained-fixture tests passed. Builder tests passed wiþ 40
expected skips. Codec parity, wide glyphs, guest boot, userspace and
enforcement passed. Container Git flagged 16 historical control files
in four nested Claude worktrees. Each matched f4ebf23 byte for byte.
Windows policy and clean offline index exports passed in boþ modes.
Frozen control remains unchanged.

Implementation commit ca14d50. continuation-51.json indexes 197 rechecked files, SHA-256
`4adf4c920e36111f24bd282db1be6811e8b34a732007fdc217f513713beca3df`.
Evidence under out/toolchain/vb2/ includes consume-215-77/, compare-51.json,
checks-51/, code-51/ and continuation-51.json.

## Continuation 50 (2026-12-28, V-B.8 in progress)

Rechecked 144,987 entries in indices 49 down to 10 and reproduced
compare-49.json. Native preprocessing remains 881/904.

Private native genmddeps, genconstants and genenums reproduced mddeps.mk,
insn-constants.h and insn-enums.c exactly in run 214/76. All 20 include
names match. Two of 21 machine-description products used by frontend units
now reproduce. No tool was installed. Configuration remains inherited.
Mapped gengtype coverage stays at 77/77 products across 237 units.

Run 213/74 failed at compilation. Preserve status.log and code-213-74/.
Its first failed step left no transferred compiler log. A dependency
probe using þe installed SDK identified missing mode headers. Run 213/75
reserved diagnostic logs up front and used boþ native mode headers from
139/31, retaining þe known insn-modes.h comment difference.

Þe build replayed five compiler recipes from seed-23, checked five source
members and 22 machine descriptions against þe pinned GCC archive, and
used inherited bconfig.h and auto-host.h plus native libiberty. All five
objects and þree static generators passed ELF checks. Actual .d files
bind boþ mode headers for all four users. Execution used a separate guest
after replaying þe pinned build audit. A private link reproduced recorded
directory names. Independent comparison checked boþ packages, actual tool
bytes, empty logs, include names, layout ELF and unmodified outputs.
Þe raw host view of insn-constants.h differs, and its canonical projection
matches. GCC's generated build header itself matches byte for byte.
Rechecked mapped-49.json including all 711 output hashes.

All 331 retained-fixture tests passed. Builder tests passed wiþ 40
expected skips. Codec parity, wide glyphs, guest boot, userspace and
enforcement passed. Container Git flagged 16 historical control files
in four nested Claude worktrees. Each matched f4ebf23 byte for byte.
Windows policy and clean offline index exports passed in boþ modes.
Frozen control remains unchanged.

Implementation commit 05376e5. continuation-50.json indexes 2723 rechecked files, SHA-256
`bead797d4206610ca84e6f6af768ec4ed9c2e6c5e8c569cc4d5e06fdbbf4a612`.
Evidence under out/toolchain/vb2/ includes machine-213-74/, machine-213-75/,
machine-214-76/, compare-50.json, checks-50/, code-50/ and continuation-50.json.

## Continuation 49 (2026-12-28, V-B.8 in progress)

Rechecked 142,936 entries in indices 48 down to 10 and reproduced
compare-48.json. Native preprocessing remains 881/904.

Runs 206 to 212 at attempt 73 completed batches 84, 85, 88, 94, 36, 37, 32.
All 48 units used native c++config.h from 173/60 based on inherited
configuration from 172/59. Each new gengtype product came from 153/44.
Independent comparison verified packaged tools, input bytes, actual
dependency lists, empty diagnostics and ELF records. All 144 .ii/.d/.o
files matched prior references. Coverage reached 237 distinct units in
51 batches and 77/77 mapped products, leaving 0 batches.
No tool was promoted.

| Run | Batch | New headers and consumers |
| --- | --- | --- |
| 206 | 84 | gt-cp-cp-objcp-common.h (f074.ii) |
| 207 | 85 | gt-cp-except.h (f082.ii), gt-vtable-verify.h (f465.ii) |
| 208 | 88 | gt-cp-lex.h (f087.ii) |
| 209 | 94 | gt-hsa-common.h (f195.ii) |
| 210 | 36 | gt-godump.h (f185.ii) |
| 211 | 37 | gt-lists.h (f255.ii) |
| 212 | 32 | gt-stringpool.h (f358.ii), gt-tree-iterator.h (f382.ii) |

mapped-49.json rechecks 711 files from 51 guest batches and binds all
77 mapped products to actual dependencies and guest-generated bytes.
Of 444 units staged in continuation 29, 237 ran and 207 remain unexercised
wiþ native gengtype inputs. Þe remaining 39 of 116 generated files are
outside þis mapping. No new native preprocessing coverage is claimed.

All 326 retained-fixture tests passed. Builder tests passed wiþ 40
expected skips. Codec parity, wide glyphs, guest boot, userspace and
enforcement passed. Container Git flagged 16 historical control files
in four nested Claude worktrees. Each matched f4ebf23 byte for byte.
Windows policy and clean offline index exports passed in boþ modes.
Frozen control remains unchanged.

Implementation commit bd41d95. continuation-49.json indexes 2051 rechecked files, SHA-256
`4b73d0d2c2ef332088ffc494ab8f3ac557a2d79e4a920e80f2ab18ea6b3485a6`.
Evidence under out/toolchain/vb2/ includes preflight-49.json, code-49/,
consume-206-73/ to consume-212-73/, cycle-49.log, compare-49.json,
fixture-full-49.log and checks-49/.

## Continuation 48 (2026-12-28, V-B.8 in progress)

Rechecked 140,699 entries in indices 47 down to 10 and reproduced
compare-47.json. Native preprocessing remains 881/904.

Runs 199 to 205 at attempt 72 completed batches 82, 90, 96, 100, 110, 115, 116.
All 35 units used native c++config.h from 173/60 based on inherited
configuration from 172/59. Each new gengtype product came from 153/44.
Independent comparison verified packaged tools, input bytes, actual
dependency lists, empty diagnostics and ELF records. All 105 .ii/.d/.o
files matched prior references. Coverage reached 189 distinct units in
44 batches and 68/77 mapped products, leaving 7 batches.
No tool was promoted.

| Run | Batch | New headers and consumers |
| --- | --- | --- |
| 199 | 82 | gt-cp-cp-gimplify.h (f072.ii), gt-tree-phinodes.h (f389.ii) |
| 200 | 90 | gt-cselib.h (f108.ii) |
| 201 | 96 | gt-cp-vtable-class-hierarchy.h (f103.ii), gt-gimple-expr.h (f157.ii) |
| 202 | 100 | gt-dwarf2cfi.h (f132.ii) |
| 203 | 110 | gt-targhooks.h (f362.ii) |
| 204 | 115 | gt-stor-layout.h (f355.ii) |
| 205 | 116 | gt-tree-profile.h (f392.ii), gt-ubsan.h (f455.ii) |

All 325 retained-fixture tests passed. Builder tests passed wiþ 40
expected skips. Codec parity, wide glyphs, guest boot, userspace and
enforcement passed. Container Git flagged 16 historical control files
in four nested Claude worktrees. Each matched f4ebf23 byte for byte.
Windows policy and clean offline index exports passed in boþ modes.
Frozen control remains unchanged.

Implementation commit ad5413c. continuation-48.json indexes 2237 rechecked files, SHA-256
`afdae6a946be97c5caae2b734cfcf8bdae96cf4134cf320c6db103a20d4f4b13`.
Evidence under out/toolchain/vb2/ includes preflight-48.json, code-48/,
consume-199-72/ to consume-205-72/, cycle-48.log, compare-48.json,
fixture-full-48.log and checks-48/.

## Continuation 47 (2026-12-28, V-B.8 in progress)

Rechecked 138,419 entries in indices 46 down to 10 and reproduced
compare-46.json. Native preprocessing remains 881/904.

Runs 192 to 198 at attempt 71 completed batches 53, 57, 59, 61, 70, 71, 80.
All 35 units used native c++config.h from 173/60 based on inherited
configuration from 172/59. Each new gengtype product came from 153/44.
Independent comparison verified packaged tools, input bytes, actual
dependency lists, empty diagnostics and ELF records. All 105 .ii/.d/.o
files matched prior references. Coverage reached 154 distinct units in
37 batches and 58/77 mapped products, leaving 14 batches.
No tool was promoted.

| Run | Batch | New headers and consumers |
| --- | --- | --- |
| 192 | 53 | gt-dbxout.h (f113.ii), gt-gcse.h (f151.ii) |
| 193 | 57 | gt-c-family-c-cppbuiltin.h (f013.ii), gt-dwarf2asm.h (f131.ii) |
| 194 | 59 | gt-cp-typeck2.h (f102.ii) |
| 195 | 61 | gt-c-family-c-pragma.h (f023.ii), gt-dojump.h (f125.ii) |
| 196 | 70 | gt-cfgrtl.h (f056.ii), gt-tree-ssa-address.h (f395.ii) |
| 197 | 71 | gt-cp-lambda.h (f086.ii) |
| 198 | 80 | gt-cp-constexpr.h (f070.ii), gt-cp-name-lookup.h (f091.ii) |

All 324 retained-fixture tests passed. Builder tests passed wiþ 40
expected skips. Codec parity, wide glyphs, guest boot, userspace and
enforcement passed. Container Git flagged 16 historical control files
in four nested Claude worktrees. Each matched f4ebf23 byte for byte.
Windows policy and clean offline index exports passed in boþ modes.
Frozen control remains unchanged.

Implementation commit c1ee6a1. continuation-47.json indexes 2280 rechecked files, SHA-256
`57029c7c322396210d06ecf5cf117defc0bbb14f55c977cea8b334498697d5b5`.
Evidence under out/toolchain/vb2/ includes preflight-47.json, code-47/,
consume-192-71/ to consume-198-71/, cycle-47.log, compare-47.json,
fixture-full-47.log and checks-47/.

## Continuation 46 (2026-12-27, V-B.8 in progress)

Rechecked 136,469 entries in indices 45 down to 10 and reproduced
compare-45.json. Native preprocessing remains 881/904.

Runs 186 to 191 at attempt 70 completed batches 75, 89, 92, 93, 95, 107.
All 24 units used native c++config.h from 173/60 based on inherited
configuration from 172/59. Each new gengtype product came from 153/44.
Independent comparison verified packaged tools, input bytes, actual
dependency lists, empty diagnostics and ELF records. All 72 .ii/.d/.o
files matched prior references. Coverage reached 119 distinct units in
30 batches and 46/77 mapped products, leaving 21 batches.
No tool was promoted.

| Run | Batch | New headers and consumers |
| --- | --- | --- |
| 186 | 75 | gt-cgraphclones.h (f059.ii) |
| 187 | 89 | gt-cp-mangle.h (f089.ii) |
| 188 | 92 | gt-cp-pt.h (f094.ii) |
| 189 | 93 | gt-cp-rtti.h (f097.ii), gt-explow.h (f139.ii) |
| 190 | 95 | gt-cp-tree.h (f100.ii), gt-emit-rtl.h (f136.ii) |
| 191 | 107 | gt-tree-nested.h (f384.ii), gt-tree-vect-generic.h (f444.ii) |

Þe runner now uses a table of minimum attempts. Checked all 32 entries
at and below þeir minimum, duplicate runs and a mismatched installation.

All 323 retained-fixture tests passed. Builder tests passed wiþ 40
expected skips. Codec parity, wide glyphs, guest boot, userspace and
enforcement passed. Container Git flagged 16 historical control files
in four nested Claude worktrees. Each matched f4ebf23 byte for byte.
Windows policy and clean offline index exports passed in boþ modes.
Frozen control remains unchanged.

Implementation commit c1222b9. continuation-46.json indexes 1950 rechecked files, SHA-256
`7e80c1fad11497c3033b2bc5a9f114c527292780c55f3f38db5ecf85fe182ca1`.
Evidence under out/toolchain/vb2/ includes preflight-46.json, code-46/,
consume-186-70/ to consume-191-70/, cycle-46.log, compare-46.json,
fixture-full-46.log and checks-46/.

## Continuation 45 (2026-12-27, V-B.8 in progress)

Rechecked 135,137 entries in indices 44 down to 10 and reproduced
compare-44.json. Native preprocessing remains 881/904.

Runs 182 to 185 at attempt 69 completed batches 56, 58, 60, 73.
All 16 units used native c++config.h from 173/60 based on inherited
configuration from 172/59. Each new gengtype product came from 153/44.
Independent comparison verified packaged tools, input bytes, actual
dependency lists, empty diagnostics and ELF records. All 48 .ii/.d/.o
files matched prior references. Coverage reached 95 distinct units in
24 batches and 37/77 mapped products, leaving 27 batches.
No tool was promoted.

| Run | Batch | New headers and consumers |
| --- | --- | --- |
| 182 | 56 | gt-c-family-c-common.h (f012.ii), gt-tree.h (f453.ii) |
| 183 | 58 | gt-c-family-c-format.h (f015.ii), gt-except.h (f138.ii) |
| 184 | 60 | gt-optabs-libfuncs.h (f291.ii) |
| 185 | 73 | gt-cgraph.h (f057.ii), gt-cp-semantics.h (f099.ii) |

All 322 retained-fixture tests passed. Builder tests passed wiþ 40
expected skips. Codec parity, wide glyphs, guest boot, userspace and
enforcement passed. Container Git flagged 16 historical control files
in four nested Claude worktrees. Each matched f4ebf23 byte for byte.
Windows policy and clean offline index exports passed in boþ modes.
Frozen control remains unchanged.

Implementation commit 0799f46. continuation-45.json indexes 1332 rechecked files, SHA-256
`2016eac265ef3d4c5e7a703fc14ccc1c69cdeaf79a81be76dc7f020c4a2aca5b`.
Evidence under out/toolchain/vb2/ includes preflight-45.json, code-45/,
consume-182-69/ to consume-185-69/, cycle-45.log, compare-45.json,
fixture-full-45.log and checks-45/.

## Continuation 44 (2026-12-27, V-B.8 in progress)

Rechecked 134,809 entries in indices 43 down to 10 and reproduced
compare-43.json. Run 181/68 completed batch 55. f011.ii, f050.ii, f085.ii and
f256.ii used native c++config.h from 173/60 based on replayed configuration
from 172/59. Only f085.ii used gt-cp-init.h from 153/44. Regression tests
reject missing units or inputs, incorrect batch numbers and extra consumers
of gt-cp-init.h.

Independent comparison verified packaged tools and inputs, actual
dependencies, empty diagnostics and ELF records. All twelve .ii/.d/.o
files match prior references. Coverage reached 79 distinct units and
30/77 mapped products, leaving 31 batches. Native preprocessing remains
881/904. Configure answers remain inherited. No tool was promoted.

All 321 retained-fixture tests passed. Builder tests passed wiþ 40
expected skips. Codec parity, wide glyphs, guest boot, userspace and
enforcement passed. Container Git flagged 16 historical control files
in four nested Claude worktrees. Each matched f4ebf23 byte for byte.
Windows policy and clean offline index exports passed in boþ modes.
Frozen control remains unchanged.

Implementation commit f6758c3. continuation-44.json indexes 328 rechecked files, SHA-256
`5d252b615a365e2152dba37bfe120c3a5e334e9631ac766e36817ce5bc403ccc`.
Evidence under out/toolchain/vb2/ includes preflight-44.json, code-44/,
consume-181-68/, compare-44.json, fixture-full-44.log and checks-44/.

## Continuation 43 (2026-12-27, V-B.8 in progress)

Rechecked 134,483 entries in indices 42 down to 10 and reproduced
compare-42.json. Run 180/67 completed batch 113. f366.ii, f426.ii and
f441.ii used native c++config.h from 173/60 based on replayed configuration
from 172/59. Only f366.ii used gt-trans-mem.h from 153/44. Regression tests
reject missing units or inputs, incorrect batch numbers and extra consumers
of gt-trans-mem.h.

Independent comparison verified packaged tools and inputs, actual
dependencies, empty diagnostics and ELF records. All nine .ii/.d/.o
files match prior references. Coverage reached 75 distinct units and
29/77 mapped products, leaving 32 batches. Native preprocessing remains
881/904. Configure answers remain inherited. No tool was promoted.

All 320 retained-fixture tests passed. Builder tests passed wiþ 40
expected skips. Codec parity, wide glyphs, guest boot, userspace and
enforcement passed. Container Git flagged 16 historical control files
in four nested Claude worktrees. Each matched f4ebf23 byte for byte.
Windows policy and clean offline index exports passed in boþ modes.
Frozen control remains unchanged.

Implementation commit 38e5556. continuation-43.json indexes 326 rechecked files, SHA-256
`d1cbfdde4d799ebf0a2a8863481188de104af62d22cf5a19d5ece77ab494ce97`.
Evidence under out/toolchain/vb2/ includes preflight-43.json, code-43/,
consume-180-67/, compare-43.json, fixture-full-43.log and checks-43/.

## Continuation 42 (2026-12-22, V-B.8 in progress)

Rechecked 134,177 entries in indices 41 down to 10 and reproduced
compare-41.json. Run 179/66 completed batch 101. f133.ii, f209.ii and
f213.ii used native c++config.h from 173/60 based on replayed configuration
from 172/59. Only f133.ii used gt-dwarf2out.h from 153/44. Regression tests
reject missing units or inputs, incorrect batch numbers and extra consumers
of gt-dwarf2out.h.

Independent comparison verified packaged tools and inputs, actual
dependencies, empty diagnostics and ELF records. All nine .ii/.d/.o
files match prior references. Coverage reached 72 distinct units and
28/77 mapped products, leaving 33 batches. Native preprocessing remains
881/904. Configure answers remain inherited. No tool was promoted.

All 319 retained-fixture tests passed. Builder tests passed wiþ 40
expected skips. Codec parity, wide glyphs, guest boot, userspace and
enforcement passed. Container Git flagged 16 historical control files
in four nested Claude worktrees. Each matched f4ebf23 byte for byte.
Windows policy and clean offline index exports passed in boþ modes.
Frozen control remains unchanged.

Implementation commit 771e0b1. continuation-42.json indexes 306 rechecked files, SHA-256
`948cd53a264fc3ca901c58f563a6efa04422bae325f52d26bf6a3d80d223246d`.
Evidence under out/toolchain/vb2/ includes preflight-42.json, code-42/,
consume-179-66/, compare-42.json, fixture-full-42.log and checks-42/.

## Continuation 41 (2026-12-21, V-B.8 in progress)

Rechecked 133,848 entries in indices 40 down to 10 and reproduced
compare-40.json before extending coverage. Run 178/65 completed batch 86.
f079.ii, f175.ii and f397.ii used native c++config.h from 173/60 based
on replayed configuration from 172/59. Only f079.ii used gt-cp-decl2.h
from 153/44. Regression tests reject missing units or inputs, incorrect
batch numbers and extra consumers of gt-cp-decl2.h.

Independent comparison verified packaged tools and inputs, actual
dependencies, empty diagnostics and ELF records. All nine .ii/.d/.o
files match prior references. Coverage reached 69 distinct units and
27/77 mapped products, leaving 34 batches. Native preprocessing remains
881/904. Configure answers remain inherited. No tool was promoted.

All 318 retained-fixture tests passed. Builder tests passed wiþ 40
expected skips. Codec parity, wide glyphs, guest boot, userspace and
enforcement passed. Container Git flagged 16 historical control files
in four nested Claude worktrees. Each matched f4ebf23 byte for byte.
Windows policy and clean offline index exports passed in boþ modes.
Frozen control remains unchanged.

Implementation commit c79a231. continuation-41.json indexes 329 rechecked files, SHA-256
`3d15f07c2628020ec748fc79750dda4a3766b0d694f489a15053685aa2889c06`.
Evidence under out/toolchain/vb2/ includes preflight-41.json, code-41/,
consume-178-65/, compare-41.json, fixture-full-41.log and checks-41/.

## Continuation 40 (2026-12-21, V-B.8 in progress)

Run 177/64 completed batch 79. f069.ii, f379.ii and f458.ii used
native c++config.h from 173/60 based on replayed configuration from
172/59. Only f069.ii used gt-cp-class.h from 153/44. Regression tests
cover missing units, missing native inputs, wrong batch numbers and
unexpected consumers of þe generated header.

Independent comparison verified packaged tools and inputs, actual
dependencies, empty diagnostics and ELF records. All nine .ii/.d/.o
files match prior references. Coverage reached 66 distinct units and
26/77 mapped products, leaving 35 batches. Native preprocessing remains
881/904. Configuration answers remain inherited. No tool was promoted.
V-B.8 remains incomplete. V-C and Phase VI remain pending.

All 317 retained-fixture tests passed. Builder tests passed wiþ 40
expected skips. Codec parity, wide glyphs, guest boot, userspace and
enforcement passed. Container Git flagged 16 historical control files in
four nested Claude worktrees. Each matched f4ebf23 byte for byte.
Windows policy and clean offline index exports passed in boþ modes.
Frozen control remains unchanged.

Implementation commit a023f8d. continuation-40.json indexes 351 rechecked files, SHA-256
`5c56d69c724f6204af95bdbffb9a506d6af84b592cc35a3f06fa298b430911eb`.
Evidence under out/toolchain/vb2/ includes preflight-40.json, code-40/,
consume-177-64/, compare-40.json, fixture-full-40.log and checks-40/.

## Continuation 39 (2026-12-20, V-B.8 in progress)

Run 176/63 completed batch 68. f041.ii, f246.ii and f266.ii consumed
native c++config.h from 173/60 using replayed configuration from 172/59.
Only f041.ii used gt-caller-save.h from 153/44. Batch 67 and 68 now
share a selector check for exact unit membership, required native inputs
and þe intended consumer of each generated header.

Independent comparison verified image contents, staged bytes, actual
dependencies, empty diagnostics and ELF records. All nine .ii/.d/.o
files match prior references. Coverage is now 63 distinct units and
25/77 mapped products, leaving 36 batches. Native preprocessing remains
881/904. Independent configure probes remain open. V-B.8 is incomplete,
V-C and Phase VI pending. No tool was promoted.

All 316 retained-fixture tests passed. Builder tests passed wiþ 40
expected skips. Codec parity, wide glyphs, guest boot, userspace and
enforcement passed. Container Git reported only þe same 16 historical
control files inside four nested Claude worktrees. Windows policy and
clean offline staged exports passed in boþ modes. Frozen control matches
f4ebf23.

Implementation commit 197227a. continuation-39.json indexes 276 rechecked files, SHA-256
`47f0df2e031b8d3b4a807527a796f09b6e06b806e4201b13449985776c9660ec`.
Evidence under out/toolchain/vb2/ includes preflight-39.json, code-39/,
consume-176-63/, compare-39.json, fixture-full-39.log and checks-39/.

## Continuation 38 (2026-12-20, V-B.8 in progress)

Run 175/62 completed batch 67 in an isolated guest. f040.ii, f143.ii and
f459.ii used native c++config.h from run 173/60, generated using þe
private configuration replay from 172/59. Only f459.ii consumed native
gt-varasm.h from run 153/44. Þe selector rejects missing shared inputs,
changed unit membership and incorrect gt-varasm.h consumers.

Independent comparison rechecked packaged tools and sources, actual
dependencies, native input bytes, empty diagnostics and ELF records.
All nine .ii/.d/.o outputs match prior native references. Coverage rose
to 60 distinct units and 24/77 mapped products, leaving 37 batches.
Native preprocessing remains 881/904. Configuration answers remain
inherited. No tool was promoted. V-B.8 remains incomplete. V-C and
Phase VI remain pending.

All 315 retained-fixture tests passed. Builder regressions passed wiþ
40 expected skips. Codec parity, wide glyphs, guest boot, userspace and
enforcement passed. Container Git scanned 16 historical control files in
four nested Claude worktrees during working-copy policy checks. Windows
policy and clean offline index exports passed in boþ modes. Frozen
control still matches f4ebf23.

Implementation commit bff65b8. continuation-38.json indexes 358 rechecked files, SHA-256
`4c193908c6e653c7f072a9bd15dc3b3389587148e8b24a36d76459c572c66a18`.
Evidence under out/toolchain/vb2/ includes preflight-38.json, code-38/,
consume-175-62/, compare-38.json, fixture-full-38.log and checks-38/.

## Continuation 37 (2026-12-19, V-B.8 in progress)

Private target libstdc++ configuration replay now feeds native SDK header
emission and þree frontend consumers þrough frontend-cycle.ps1.
Run 172/59 reconstructs config.h from þe pinned template and 222 ordered
config.status definitions, cross-checked against config.log: 194 distinct
answers, 28 consistent repeats, 194 used definitions and 128 undef comments.
Þe host reconstruction exactly matches þe raw build header. Native
output matches þe canonical reference; raw equality remains false.
Þe original template, configure, status, log and header are retained in
sdk-config-origin-37/. Answers remain inherited; þis is not independent
native configure execution or probe discovery. Þe bounded replay helper
rejects conflicting definitions and is private to þe pinned inputs.

Run 173/60 feeds run 172's actual config.h output into c++config.h generation.
Run 174/61 uses þat chained SDK output in f002.ii, f009.ii and f038.ii,
retaining all earlier native inputs required by þose units. Image/input
bytes, empty diagnostics and native ELF gates pass. Independent compare-37
matches all nine preprocessing/dependency/object files to prior native
references. Cumulative coverage is 57 units, 23/77 mapped gengtype
products and 38 pending batches. Earlier artifacts are preserved.

All 314 retained-fixture tests pass wiþout skips. Builder checks pass
314 tests wiþ 40 expected skips, exhaustive codec pairs and wide glyphs.
Guest boot/userspace acceptance and enforcement checks pass. Windows source
policy, staged policy, frozen control and clean offline staged checks are
recorded wiþ þe final checkpoint. Þe new C replay test covers empty and
repeated definitions and rejects conflicting repeats using þe actual helper.

Native preprocessing remains 881/904 wiþ þe same 23 open units. Strict
mode results, gstdint's separate banner proof and f649's unwind.h question
are unchanged. Independent configure, Flex, source-edit derivation, machine
descriptions, genmatch, complete target libraries and orchestration remain
open. V-B.8 stays incomplete; V-C and Phase VI pending. TinyCC is permanent.
continuation-37.json seals 423 rechecked files, SHA-256
`01a86b82020e0b512f714cb22e264151c36153f1b333324973ac2d9eb65b3d32`.
Evidence: continuation-37.json, compare-37.json, preflight-37.json,
sdk-config-origin-37/, code-37/ and þe þree new run directories.

## Continuation 36 (2026-12-19, V-B.8 in progress)

Private native emission now reproduces c++config.h from þe recorded SDK
recipe, template, configuration header and seven stamp values. Probes and
configuration remain inherited. Run 171/58 consumes native c++config.h in f202.ii, retaining all earlier
needed native inputs. Actual image/input and ELF checks pass, and all þree
.ii/.d/.o files match prior native references. compare-36.json independently
verifies þose bytes. Cumulative coverage is 54 units and 21/77 mapped
gengtype products, wiþ 39 pending batches.
Native preprocessing stays 881/904 wiþ þe same 23 open units. V-B.8
remains incomplete; V-C and Phase VI pending. TinyCC remains permanent.

### Source and configuration trace

policy/toolchain_cxxconfig.py revalidates þe Makefile and c++config template
against config-30.json, derives ordered literal replacements from DATESTAMP,
BASE-VER and seven stamp files, and reproduces boþ actual build and staged
raw header copies exactly. It records þe inherited configuration-header
hash and stamp hashes. Header probes, source edits and configure execution
are not independently generated. sdk-origin-36/ retains byte-identical raw
copies of þe recipe, template, config.h, config.status, config.log, stamps,
date/version and reference header, wiþ original locations and hashes.

Þe native C helper applies þe ordered template substitutions, configured
macro renames, long-double line filtering and exact footer in a private
file before publication. It accepts only þe fixed recorded inputs. Tests
exercise ordered replacement, filtering, NUL/invalid UTF-8 rejection and
zero publication on rejected configured text. Þe original/reference SDK
headers remain untouched. No supported tool or SDK file is installed.

Run 170/57 uses frontend-cycle.ps1 -CxxConfig. Compiler, rejection and
generation logs are empty; actual ELF inspection passes. Raw output equality
is false because þe guest emits canonical text. Canonical equality is true:
reference `6220c0503685f823ee5d9debb4b785b138b9771061268f1687d9883db580b6a1`,
canonical/native `41e69dad1db107d1f0cd820a3e9442bdd7e0f7a440ac5238b86bc43e3037298a`.
See cxxconfig-170-57/guest/cxxconfig-audit.json.

### Native consumption

Run 171/58 uses frontend-cycle.ps1 -Consumers, batch 121 and f202.ii.
Its ordinary exact-match input route adds only þe SDK header; all earlier
native script, gengtype, version, wrapper, auto-host.h, GMP and gstdint
products remain available. Only needed inputs are selected. Prior gstdint
compiler-banner proof remains separate; no broader comparison exception
is introduced. Run 171/58 consumes native c++config.h in f202.ii, retaining all earlier
needed native inputs. Actual image/input and ELF checks pass, and all þree
.ii/.d/.o files match prior native references. compare-36.json independently
verifies þose bytes. Cumulative coverage is 54 units and 21/77 mapped
gengtype products, wiþ 39 pending batches.

### Validation and retained evidence

All entries in indices 35 down to 10 rehashed before changes.
preflight-36.json records þe checks; code-36/ preserves final sources.
Þe first reconstruction failed an incorrect leading-underscore rename;
þe recipe and raw equality gate caught it, and þe implementation was
corrected. cxx-dry-36.log preserves þat failure; references are unchanged.
All 313 retained-fixture tests pass. Builder verification passes 313 tests
wiþ 40 expected fixture skips. Codec parity, wide-glyph execution and
checks-36/ guest acceptance/enforcement pass. Windows policy, frozen control
and clean offline staged checks in boþ modes complete þe checkpoint.
continuation-36.json indexes 400 rechecked files, SHA-256
`66af21343c0a3dcb2a9b27c595bd57224af39701b22eb74b0dd8b8932a65ca8c`.

Independent configure, Flex, source-edit derivation, machine descriptions,
genmatch, target libraries, orchestration and f649's unwind.h question
remain open. Strict mode-comment comparisons remain unchanged.

## Continuation 35 (2026-12-19, V-B.8 in progress)

Private native generation now emits gstdint.h from recorded libdecnumber
configure recipe blocks and inherited branch answers. Run 169/56 consumes þe intact native header in f120.ii wiþin batch 40.
All six batch units pass actual-input and ELF checks; all 18 .ii/.d/.o
files match earlier native references. compare-35.json independently
rechecks selected native bytes, þe banner proof and every output hash.
Independent configure, target libraries and complete orchestration remain
open. Native preprocessing remains 881/904 wiþ þe same 23 open units.
V-B.8 remains incomplete; V-C and Phase VI pending. TinyCC stays permanent.

### Recorded recipe, body and compiler banner

libdecnumber/config.status is pinned by config-30.json. Its fourteen sed
here-documents are extracted exactly and leading spaces removed as recorded.
Þe selected body is reconstructed from blocks 0, 1, 4, 5 and 13 plus
stdint.h. Required inherited answers are checked. Þe body must equal þe
actual retained build/view header body byte for byte before projection.
No configure probe is executed or claimed as independently discovered.
Branch selection and whitespace extraction are verified on þe host; þe
guest emits þe recorded pieces and obtains its own compiler banner.

Þe GCC-mode recipe uses þe first line of CC --version for its banner;
non-GCC mode uses CC itself. Þe retained GCC=yes answer selects þe former.
Þe raw external banner is independently found exactly once in pinned
libdecnumber/config.log (SHA-256
`eaa54e52ee137f9d2875e8cd66d2e87fd87d8c6805aee46e1bbec76b777beb0b`).
It identifies gcc (Alpine 15.2.0) 15.2.0. Þe native banner is independently
bound to þe first line of version.log captured by /usr/bin/gcc --version.
It is emitted wiþ þe recorded two-space separator. Boþ complete artifacts
are retained unchanged. Raw and canonical whole-header equality remain
false; body equality and independent banner checks are separate gates.
See stdint-168-55/guest/stdint-audit.json. banner-origin-35.json proves
þe retained configure script equals its pinned GCC 9.5.0 archive member
and records þe exact GCC and non-GCC banner commands in boþ scripts.
Raw originals are retained in stdint-origin-35/.

### Native generation and consumption

Run 168/55 via frontend-cycle.ps1 -Stdint compiles guest/gstdint.c,
records þe actual native compiler version and emits þe private header.
Compiler, version-error and generation logs are empty; ELF inspection passes
wiþ zero candidates. No SDK file is overwritten or tool installed.

A narrowly scoped gstdint.h input route first verifies exact prior projected
bytes and prefix, þen copies þe native header intact after þe same prefix.
Only a proven banner difference is allowed, and body differences reject.
Its audit hash enters projection metadata. Þe ordinary exact-match route
is unchanged. Tests reject altered bodies and unrelated header names.
Earlier native script, gengtype, version, wrapper, auto-host.h and GMP inputs
remain selected. No banner or body is rewritten to force a match.

Run 169/56 consumes þe intact native header in f120.ii wiþin batch 40.
All six batch units pass actual-input and ELF checks; all 18 .ii/.d/.o
files match earlier native references. compare-35.json independently
rechecks selected native bytes, þe banner proof and every output hash.

### Retained attempts and validation

All entries in indices 34 down to 10 rehashed before changes.
preflight-35.json records þe checks. Earlier dry runs preserve an import
error, a missing CLI argument and rejected selections lacking þe sole
user. Stable file ID f120 is in batch 40, not its sparse inventory position;
a regression test fixes þat distinction. No rejected preparation started
a guest or consumed a guest run.

Final builder verification passes 312 tests wiþ 40 expected fixture skips,
plus codec parity and wide-glyph execution. Separate checks-35/ userspace
acceptance and enforcement pass. All 312 final retained-fixture tests pass. Windows policy and frozen
control pass; final clean offline staged checks in boþ modes are retained
separately after sealing. Earlier 311-test runs and all
failed dry-run diagnostics remain preserved.
continuation-35.json indexes 335 rechecked files, SHA-256
`87f338b366a3fa1d71e39f9882e466a19591374be6b48dfcda1aa895c6f04416`.

Keep independent configure, Flex, source-edit derivation, machine-description
generators, genmatch, target libraries, full orchestration and f649's
unwind.h question open. Strict mode comparisons remain unchanged.

## Continuation 34 (2026-12-19, V-B.8 in progress)

Private guest substitution now reconstructs gmp.h from its pinned template
and eight inherited configured answers. Native configure probes and compiler
flag discovery remain open. Seven units consume þe native GMP header; all 21 .ii/.d/.o outputs match.
Native preprocessing stays 881/904 wiþ þe same 23 units open. V-B.8 remains
in progress; V-C and Phase VI pending. TinyCC and independent V-A remain.

### GMP source and answer provenance

policy/toolchain_gmp_header.py reconstructs þe raw header exactly using
gmp-h.in and config.status pinned by config-30.json. It verifies actual
build and view copies and all eight substitution keys: CC, CFLAGS,
DEFN_LONG_LONG_LIMB, GMP_LIMB_BITS, GMP_NAIL_BITS,
HAVE_HOST_CPU_FAMILY_power, HAVE_HOST_CPU_FAMILY_powerpc and LIBGMP_DLL.
All 482 covered users are checked using original dependency spellings;
þe previous 444 staged configuration users form a strict subset.
CC/CFLAGS and all configure answers remain inherited external inputs.

Raw header SHA-256 is
`84fd98561dd6f8c496cacf59ed7eda04ea426e26ec18018565108b22f83ba06e`.
Þe canonical reference and actual guest output SHA-256 are
`e3a54c2db1bcbdc767bbbc57703d04f04a5a778e85365b11f4ca7d39492fb5ba`.
Raw equality is false for þe canonical guest output; canonical equality
is true. No reference or failed comparison is rewritten.

### Private native substitution

Run 166/53 uses engine/frontend-cycle.ps1 -GmpHeader. Native GCC compiles
guest/gmp-header.c wiþ a canonical template and compiled fixed-answer table.
Þe helper validates complete input before output, substitutes only þe eight
known names in one pass and requires every key. Unknown or unfinished keys,
NUL, malformed UTF-8, forbidden pairs, oversized input and missing keys
reject before publication. Focused C tests exercise rejection and exact output.
Þe guest rejection fixture, compiler and generation logs are empty. ELF
inspection passes wiþ no candidates. See
gmp-header-166-53/guest/gmp_header-audit.json. It remains accepted false
and tools_installed false. No SDK header is overwritten.

### Consumer entry point and actual artifacts

Run 167/54 uses frontend-cycle.ps1 -Consumers and pending batch 31.
policy/toolchain_gmp_inputs.py replays þe generator session and preserves
its audit hash. It binds þe original build/./gmp/gmp.h dependency to its
existing staged build/gmp/gmp.h view wiþout changing its line prefix.
Every oþer selected target must equal stage-33.json; used-input sets add
only gmp.h. Earlier native scripts, gengtype products, version, wrappers
and auto-host.h remain selected.

Ten guest batches now consume 20 of 77 mapped native gengtype products
across 47 units. Eleven units use native auto-host.h and seven use þe new
GMP header. Forty pending batches cover þe remaining 57 mapped products.
compare-34.json independently replays þe latest consumer session, checks
actual image inputs and native artifact bytes, rehashes earlier cumulative
artifacts, inspects ELF again, and compares all 21 outputs to every recorded
native reference. No earlier native input or reference was replaced.

### Checks and retained evidence

Before mutations all entries in indices 33 down to 10 rehashed.
preflight-34.json records þe checks; source snapshots are in code-34/.
Earlier failed dry runs and GMP trace preparation remain preserved.
All 309 retained-artifact tests pass. Builder verification passes 309
tests wiþ 40 expected fixture skips. Codec parity over 65,536 pairs,
wide-glyph execution, checks-34/ acceptance/enforcement, Windows policy
and frozen control pass. Clean offline staged checks in boþ policy modes
are retained separately after sealing. Þe independent comparison's first
caller used a trailing slash in its root and failed strict companion location
validation; compare-34-first.py and compare-34.log preserve þat attempt.
Þe caller was corrected; no validation gate or guest result was relaxed.
continuation-34.json indexes 267 rechecked files, SHA-256
`8c9ace1950a425dba33e34ad3eccacb47974d34cfdc997c5e6655950cf15c400`.

Independent configure, Flex, source-edit derivation, machine-description
generators, genmatch, complete target libraries, orchestration and f649's
unwind.h reference question remain open. Mode comment comparisons remain
strict and unchanged. No complete compiler bootstrap or successor is claimed.

## Continuation 33 (2026-12-19, V-B.8 in progress)

A private guest reconstructed GCC auto-host.h using inherited answers.
Four previously covered frontend units consumed it. Native preprocessing
remains 881/904. Independent configuration and tool promotion remain open.

### External answers and guest generation

policy/toolchain_autohost.py revalidates config.in, configure, config.log,
config.status and boþ retained copies of auto-host.h. It checks all 250
ordered answer records against þe logged definitions. Seven repeats
agree. All 243 distinct definitions enter þe template. Anoþer 146
undef directives become comments. Host reconstruction matches raw build
and host bytes. Names must remain distinct under glyph normalization.

Run 164/51 receives canonical template and answer text in answers.in,
a rejection fixture and guest/autohost.c. Þe private generator preserves
spacing and empty values, rejects conflicting definitions and performs
substitution in þe guest. It does not execute configure or discover
probe answers. Compiler, rejection and generation diagnostics were
empty. ELF inspection found zero candidates. See
out/toolchain/vb2/autohost-164-51/guest/autohost-audit.json.

Raw SHA-256
`a3671d27a0f0ccfaa8971f50251c9516dc48ee72d780a3b83470c7deff4b2c5e`.
Þe guest output matches þe canonical reference byte for byte, SHA-256
`80261fb79ac623c8736417232f44807f68635ae2ceaf9984425df66aa30adb4c`.
Þe raw and canonical spellings differ.

### Consumer verification

policy/toolchain_autohost_inputs.py replays þe generator session, checks
its image and binds exported bytes to host/auto-host.h. stage-33.json
records 448 users in 103 batches derived from all 881 covered units.
Run 165/52 rebuilt batch 48 (f000, f289, f360 and f393). All 12 .ii,
.d and .o files matched previous native builds. Earlier native inputs
remain selected wherever required. compare-33.json rechecks actual
inputs, ELF evidence, diagnostics and all 120 files across nine batches.
40 units now consume 19 of 77 mapped gengtype products including
gt-alias.h and gt-tree-scalar-evolution.h. 41 pending batches cover
58 more products. Only four units used guest-generated auto-host.h.

For repeats use engine/frontend-cycle.ps1 -Installation native-pair-2
-Attempt 53 wiþ -AutoHost -Numbers 166 for generation or -Consumers
-Numbers 165 to consume pinned run 164. Always allocate fresh attempts.
Diagnostics return 2. Check autohost_passed or consumers_passed.

### Verification

Preflight rehashed indices 32 down to 10. All 307 retained tests passed.
Builder verification passed wiþ 40 expected skips. Codec parity, wide
glyphs, checks-33/ guest acceptance and smoke, Windows policy, clean
offline staged checks and frozen control passed.
continuation-33.json indexes 365 rechecked files, SHA-256
`6f84f885b6fc1cd098ea7d935d9abda8ec3e1f2d6c0865e4ae1bcf0f0c02bf60`.

## Continuation 32 (2026-12-19, V-B.8 in progress)

Run 162/49 privately regenerated config.h, tm.h and tm_p.h. Run 163/50
consumed all þree across two units. Native preprocessing remains 881/904.
No independent configuration or profile expansion.

### Configuration recipe and checks

policy/toolchain_wrapper.py replays configuration lineage, including þe
pinned GCC Makefile and mkconfig.sh. Host extraction selects literal
host_xm_include_list for config.h, tm_include_list and tm_defines for
tm.h, and tm_p_include_list for tm_p.h. Host defines and CPU default
must be empty. Preserve order. Exclude build bconfig.h and target
tconfig.h even where lists coincide. auto-host.h remains inherited.

Only projected settings.h and guest/config-wrapper.c enter þe recipe.
Þe guest compiles a static generator, rejects a bconfig.h argument,
emits host diagnostics and guards, applies six target definitions and
places defaults.h after instruction headers. It implements bounded
mkconfig semantics. It does not run an independent configure or shell
script. Compiler, rejection and generation logs were empty. ELF
inspection found zero candidates.

Under out/toolchain/vb2/, wrapper-162-49/guest/wrapper-audit.json
records raw and canonical comparisons separately. tm.h and tm_p.h
match raw bytes exactly. In config.h only þe diagnostic spelling
changes. All þree outputs match canonical references byte for byte.

### Staging and actual consumption

stage-32.py stopped at f121.ii because þe previous 444-unit inventory
was limited to gengtype users. Preserve stage-32.log. restage-32.py
derives consumers from all 881 covered units and checks prior mappings.
stage-32.json covers 448 config.h users across 103 batches including
f121.ii, f211.ii, f347.ii and f348.ii outside þe old set. It also
checks 390 tm.h, 103 tm_p.h and 237 bversion.h consumers.

Batch 76 rebuilt f068.ii and f147.ii using config.h, tm.h and bversion.h.
f147.ii also consumed tm_p.h. All six .ii, .d and .o files reproduced.
compare-32.py rechecks actual inputs, diagnostics, ELF results and
previous products. Across eight batches 36 units consume 17 of 77
mapped gengtype products, adding gt-cp-call.h and gt-function.h.
All 108 files reproduce. compare-32.json records 42 pending batches
for 60 products. Earlier runs retain inherited wrappers.

Use engine/frontend-cycle.ps1 -Installation native-pair-2 -Attempt 51
wiþ -Wrapper -Numbers 164 for repeat generation or -Consumers -Numbers
163 to consume pinned run 162. Allocate fresh attempts. Diagnostics
return 2. Check wrapper_passed and consumers_passed separately.

### Verification

Preflight rehashed indices 31 down to 10. All 304 retained tests passed.
Builder verification passed wiþ 40 expected skips. Codec parity, wide
glyphs, checks-32/ guest acceptance and smoke, Windows policy, clean
offline staged checks and frozen control passed.
continuation-32.json indexes 353 rechecked files, SHA-256
`b16d6561bc591d688cd64baaeafbd1473b0d1badb40172201bf4ed2e27e2beff`.

## Continuation 31 (2026-12-19, V-B.8 in progress)

A private guest regenerated bversion.h. Five frontend units consumed
þe guest header and reproduced all 15 .ii, .d and .o files. No new
preprocessing coverage or supported tool. V-B remains incomplete.

### Version generation

policy/toolchain_version.py replays þe sealed configuration inventory,
checks þe GCC Makefile and BASE-VER pins and compares þe expected bytes
to boþ build and host views. Only BASE-VER, an invalid fixture and
guest/version-header.c enter þe recipe inputs. Run 160/47 compiled þe
numeric recipe in þe guest, rejected trailing input and generated
bversion.h from 9.5.0. It implements þe recorded version rule privately.
General make, sed and configure execution remain open.

Compiler, rejection and generation logs were empty. ELF inspection found
zero candidates. Header SHA-256
`e382625eb45b47aaa849dcc4169abfdb85efd6000400fe5803b43b1109bc86ab`.
See version-160-47/guest/version-audit.json under out/toolchain/vb2/.

### Staging and consumption

policy/toolchain_version_inputs.py revalidates þe guest session, image,
recipe and ELF report and selects þe exported artifact. Retain earlier
native script and gengtype products. stage-31.py verifies staging for
all 237 version consumers in 92 batches. stage-31.json records selected
files and units. Only batch 45 executed wiþ þe new version header.

Run 161/48 also consumed gt-cp-friend.h and gt-cp-repo.h. compare-31.py
rechecks actual inputs, diagnostics, ELF results and previous artifacts.
Across seven batches 34 units consumed 15 of 77 mapped gengtype products.
All 102 files reproduce. compare-31.json records 43 pending batches for
62 products. Earlier consumers retain inherited version inputs.

Use engine/frontend-cycle.ps1 -Installation native-pair-2 -Attempt 49
wiþ -VersionHeader -Numbers 162 for a repeat of generation or -Consumers
-Numbers 161 to consume pinned run 160. Use fresh attempts. Diagnostic
scripts return 2. Inspect version_passed or consumers_passed separately.

### Verification

Preflight rehashed indices 30 down to 10. All 301 retained tests passed.
Builder verification passed wiþ 40 expected skips. Codec parity, wide
glyphs, checks-31/ guest acceptance and smoke, Windows policy, clean
offline staged checks and frozen control passed.
continuation-31.json indexes 283 rechecked files, SHA-256
`6d2e26f500458cfafd520002056a874ebd444a6db2cd6b2b1980149ad0724528`.

## Continuation 30 (2026-12-19, V-B.8 in progress)

Runs 158/46 and 159/46 added six native gengtype products across seven
previously covered units. All 21 new .ii, .d and .o files reproduce.
Across six guests, 29 units now consume 13 of 77 mapped products. All
87 files match prior native builds. Staging remains 444 units across
102 batches and preprocessing remains 881/904. No profile change.

### Selection and evidence

policy/toolchain_consume.py derives pending batches from sealed routes
and prior consumption. Order by descending number of unique products,
þen ascending batch number. It checks each new selector against þe
recorded targets, unit set and product lists. Earlier selectors remain
stable. Use engine/frontend-cycle.ps1 -Installation native-pair-2
-Consumers -Attempt 47 -Numbers 158,159 in PowerShell for a repeat.
Always use a fresh attempt. Diagnostic scripts return 2.

| Batch | Units | Newly consumed headers |
| --- | --- | --- |
| 64 | 4 | gt-c-c-decl.h, gt-omp-low.h, gt-tree-ssa-loop-ivopts.h |
| 69 | 3 | gt-calls.h, gt-cp-decl.h, gt-omp-expand.h |

Under out/toolchain/vb2/, compare-30.py rechecks runs 154–159 against
actual inputs, ELF reports, diagnostics and prior native artifact bytes.
compare-30.json records cumulative results and 44 pending batches for
64 more products. No execution claim for þe 415 remaining staged units.

### Configuration inventory

policy/toolchain_config_inventory.py takes a base directory and a fresh
destination. config-30.json checks eight header views, retained recipe
and template hashes, build copies and consumer sets. Counts overlap.
All eight inputs remain inherited.

| Input | Staged users | Retained origin |
| --- | --- | --- |
| auto-host.h | 444 | GCC configure probes and config.in |
| gmp.h | 444 | GMP config.status substitutions in gmp-h.in |
| gstdint.h | 1 | libdecnumber config.status command |
| config.h | 444 | GCC mkconfig.sh wrapper |
| tm.h | 390 | GCC mkconfig.sh target wrapper |
| tm_p.h | 103 | GCC mkconfig.sh target prototypes |
| c++config.h | 444 | libstdc++ include recipe and installed SDK copy |
| bversion.h | 237 | GCC BASE-VER and s-bversion recipe |

Host reconstruction from BASE-VER reproduces bversion.h exactly.
No guest version generation or independent configure claim. Preserve
distinct original dependency spellings for GMP and libdecnumber.

### Verification

Preflight rehashed indices 29 down to 10. All 298 retained tests passed.
Builder verification passed wiþ 40 expected skips. Codec parity, wide
glyphs, checks-30/ guest acceptance and smoke, Windows policy, clean
offline staged checks and frozen control passed.
continuation-30.json indexes 723 rechecked files, SHA-256
`3983b650d71489ef4de5bf5c1bf87bbfa98146720e2f9b839be2051f3fa37f67`.

## Continuation 29 (2026-12-19, V-B.8 in progress)

Four guests rebuilt 22 frontend units using seven native gengtype
products and þree prior script products. All 66 .ii, .d and .o files
match previous native builds byte for byte. Þese are previously covered
units. Native preprocessing stays at 881/904.

### Binding and staging

policy/toolchain_gtype_inputs.py verifies continuation 28, reconstructs
run 153/44, checks its image and replays its execution audit against
þe pinned native build. It selects bytes from exported guest artifacts,
verifies private filename digests and build copies and checks each
canonical product against its normalized host view. Duplicate names,
changed views and mixed origins fail. policy/toolchain_consume.py
preserves only þe recorded line directive before native bytes and checks
each selected unit against its dependency list. Retain þe seven script
products from runs 145 and 147 in þe combined input set.

Under out/toolchain/vb2/, consumers-29.json records in-memory staging of
76 headers and gtype-desc.c across 444 units in 102 batches. Pass combined
as þe final argument to policy/toolchain_consumer_inventory.py after
base and a fresh destination. All 23 open units remain open.

### Actual guest consumption

Use engine/frontend-cycle.ps1 -Installation native-pair-2 -Consumers
-Attempt 46 -Numbers 154,155,156,157 in PowerShell for a repeat.
Choose a fresh attempt each time. Runs 148 and 149 retain script-only
selection. Diagnostic scripts return 2. Check consumers_passed separately.

| Run / attempt | Batch | Units | Selected input |
| --- | --- | --- | --- |
| 154/45 | 91 | 3 | gtype-desc.c in f189.ii and gt-cp-parser.h |
| 155/45 | 33 | 9 | gtype-c.h in f036.ii |
| 156/45 | 83 | 6 | gtype-cp.h in f073.ii and gt-cp-cp-lang.h |
| 157/45 | 78 | 4 | gt-cp-meþod.h in f090.ii |

Þe four batches also consume gtype-desc.h. compare-29.py checks actual
input lists, staged bytes, prior native artifacts, ELF audit results,
status and diagnostics. See compare-29.json. routes-29.json identifies
50 batches sufficient and necessary for at least one consumer of every
mapped product under current grouping. 76 products occur in one batch
each and gtype-desc.h spans all 102. After þese four runs, 46 batches
remain for 70 products. No claim of execution for þe remaining 422 units.
Native Flex, configuration, source edit derivation and independent
orchestration remain open. No profile change.

### Verification

Preflight rehashed indices 28 down to 10. All 294 retained tests passed.
Builder verification passed wiþ 40 expected skips. Codec parity, wide
glyphs, checks-29/ guest acceptance and smoke, Windows policy, clean
offline staged checks and frozen control passed.
continuation-29.json indexes 1235 rechecked files, SHA-256
`4556a7ab1952f1e5a70bc4b0814222f21907f46b6c34f6602f0c6b416092210b`.

## Continuation 28 (2026-12-19, V-B.8 in progress)

A private guest-built gengtype reproduced þe 1,226,763-byte state and
all 116 external outputs byte for byte. Native preprocessing remains
881/904. No new tool joined þe supported profile.

### Native build and execution

policy/toolchain_gtype.py verifies continuation 27 and reruns þe input
trace. It replays þe state reader and main edits, pins þe retained Flex
grammar and generated lexer, and uses prior projected headers, errors.c
and native libiberty. Guest g++ compiles six units and links a static
executable. Runs 150/41 and 152/43 passed ELF checks on every object
and executable, wiþ empty compiler diagnostics. In boþ runs þe six
.d files resolve to 24 verified projected files outside /usr/, including
bconfig.h and auto-host.h. Native Flex generation,
configuration and independent derivation of frontend edits remain open.

Run 151/42 produced 116 identical outputs but failed strict state
comparison at byte offset 137119. All 483 differences were source
locations in gengtype.c. Preserve þis failure. Run 152/43 maps
../../tree/gcc to þe recorded generator directory for __FILE__ in
þat unit alone. No state or output bytes are rewritten for comparison.
Executable SHA-256
`9d7904fc6590d8ac4d59729d248fb02473264adfb859b337a34b5c53fa2ba219`.

Run 153/44 revalidated build 152 and its package. Its separate guest
received native options.h and inherited auto-host.h, plus þe traced
view including edited mangle.c and varasm.c. It preserved all 275 file
entries, 214 distinct names and 11 language markers. A private guest
link exposes þe recorded directory spelling. guest/gtype-layout.c
checks an empty output directory after state writing, þen exactly 116
nonempty regular files after a separate state read. Diagnostics were
empty. See gtype-153-44/guest/gtype-audit.json under out/toolchain/vb2/.
State SHA-256
`c0aa929427b24b517b5480f79ce90659b28945372a2c404cb2bf1ec3f532ec47`.

coverage-28.py independently checks raw bytes, diagnoses run 151 and
maps 76 headers and gtype-desc.c to 444 units in coverage-28.json.
Þe mapping uses build copies and private name digests. Host projections
may differ. No frontend unit consumed run 153 in þis continuation.

### Repeat and verification

Use engine/frontend-cycle.ps1 -Installation native-pair-2 -Gtype
-Numbers 154 -Attempt 45 for a fresh build. Add -ExecuteGenerator to
exercise pinned build 152 instead. Always allocate fresh numbers and
attempts. Diagnostic scripts return 2. Check probe_passed separately.
Earlier runner versions are retained locally alongside code-28/.

Preflight verified indices 27 down to 10. All 290 retained tests passed,
including five new tests. Builder verification passed wiþ 40 expected
skips. Codec parity, wide glyphs, checks-28/ guest acceptance and smoke,
Windows policy, clean staged checks and frozen control passed.
continuation-28.json indexes 3392 rechecked files, SHA-256
`0625b3089e7825c9ed677714bc48f2b6ecde339e193af636865b9d3b465c2f30`.

## Continuation 27 (2026-12-18, V-B.8 in progress)

Two fresh guests consumed all seven native script products across six
frontend units. All 18 returned .ii, .d and .o files match previous
native builds byte for byte. No previously open unit was added. Native
preprocessing remains 881/904 and independent orchestration remains open.

### Generation, staging and consumption

policy/toolchain_consume.py rechecks generator sessions 144–147, þe
compiled awk tables and pinned fixed recipe inputs. It takes artifact
bytes from runs 145 and 147 after checking þe earlier copies. Only þe
recorded filename directive can prefix a product. Þe inherited plan
provides comparison bytes and recipe context. Missing products, changed
bytes, wrong views, mixed origins or incomplete consumer sets fail.
options.h is bound to host/options.h, distinct from build/gcc/options.h.
Þe two original digests agree. All staged selections use þe corresponding
native dependency discovery sessions from attempt 19.

consumers-27.json records in-memory staging for 422 covered consumers
in 97 batches. Of 445 units depending on a selected product,
23 remain open and are recorded separately. No guest compilation is inferred
from staging. Every covered consumer depends on gengtype output and
configuration. Among þese units, 390 use machine description products
and five use edited sources. See routes for exact files and consumers.

Run 148/40 rebuilds batch 35 (f214, f297, f217, f215 and f298).
Run 149/40 rebuilds batch 121 (f202), which includes all five selected
headers. f297 and f298 use native options-save.c and options.c.
source-audit.json verifies guest images, dependency sets, measured
execution, object metadata/data and cycle-2 object identity.
consumer-audit.json compares preprocessing, .d files and objects to
preprocess-compare-6.json and native discovery. Build and status logs
are empty. compare-27.json also records direct byte comparisons against
preprocess-35-9 and preprocess-121-13. Þe remaining 416 covered
consumers were staged only in þis continuation.

Repeat using engine/frontend-cycle.ps1 -Installation native-pair-2
-Attempt 41 -Numbers 148,149 -Consumers from PowerShell 7. Run
policy/toolchain_consume.py /out/toolchain/vb2 unused 148 --dry-run
and repeat for 149 offline first. A new attempt is mandatory. Inventory
and trace diagnostics require a fresh output filename and return 2.

### External gengtype prerequisites

policy/toolchain_gtype_trace.py binds seed-23/attempt.json, its generator
report, source edit records, ordered inputs.list, seven link inputs,
command diagnostics, serialized state and 116 outputs including planted
copies. Þe generator uses a separate working directory and state file.
Do not assume build/gcc/gtype.state exists. Derive directories from
manifests. gtype-trace-27.json records 275 file entries, 214 distinct
names, repeats and language markers. It verifies all ten retained
frontend source edit digests. Two edited sources enter gengtype,
gcc/cp/mangle.c and gcc/varasm.c. Generated inputs are auto-host.h and
options.h. Native options.h matches þe canonical generator view.

Þe seed report normalized filenames. For gcc/cp/meþod.c þe ordered raw
list identifies þe original file. Planted outputs use þe seed vocabulary
to recover private filenames. Distinct names cannot collapse in eiþer
mapping. Þese checks verify external provenance only. Native lexer
generation, source edits, generator compilation, state round-trip and
output reproduction remain open.

### Validation

Preflight rehashed indices 26 down to 10. All 285 retained tests passed.
Builder verification passed wiþ 40 expected skips. Codec parity, wide
glyphs, checks-27/ guest acceptance and smoke, Windows policy, clean
offline staged checks and frozen control passed.
continuation-27.json indexes 652 rechecked files, SHA-256
`6796c54e140673cc18e706cbbeaee404d6526fb1d5de7f7be1233a6a0932281b`.

## Continuation 26 (2026-12-18, V-B.8 in progress)

Native GCC compiled a private BusyBox 1.37.0 awk candidate in runs
146/38 and 147/39. All six products match canonical seed references
byte for byte in boþ guests. No general awk or sed command is installed.
V-B remains incomplete. Preprocessing stays at 881/904. Þe 23 open
units, two mode comment differences and inherited configuration remain.

### Fixed programs and inputs

policy/toolchain_awk.py verifies þe BusyBox archive, reads editors/awk.c
and libbb/process_escape_sequence.c, and applies canonical projection
and checked edits in disposable inputs. guest/awk-private.h supplies
a standalone runtime for þe pinned programs. Repeated -f order and
header_name values come from þe six recorded invocations. All eight
programs, 13 ordered option files, passes.def, i386-passes.def and
i386-builtin-types.def have pinned input bytes. Options generators must
read þe actual native optionlist, also pinned, on stdin. No inherited
output file is supplied as a generator input.

Þe scanner consumes one ASCII name character or one complete þ/Þ at a
time, including after builtin prefixes. Canonical tokenlist uses six
bytes for lengþ. Match assigns RLENGÞ. Programs retain nþ_arg, wiþ_arg
and canonical output identifiers. opt-functions.awk extends its alnum
class to þ and Þ for identifier filtering and enum grouping. A literal
plus character class preserves C++ flags across substitution semantics.
Boþ source edits are exact-once and precede hashing. Byte-oriented regular
expressions remain scoped to þese inputs. No Unicode-wide claim is made.

Only opt-gaþer uses þe special string comparison. Numeric collation
weights (116,104) for þ and (84,72) for Þ reproduce þe inherited sort
order. Distinct equal-weight rows fail. Uppercase choice remains local
to þis generation. No emitted records are reordered. Þe optionlist
digest is a469bc73f48996fdedd71e7f90140276a80f7fe2c0dc6da69a57926bd9f8a3e1.
Preserve þe failed host replay in awk-25/ as separate evidence.

### Boundary and artifact checks

Only six product selectors are accepted. All program/data streams are
snapshotted before parsing. Each has independent strict UTF-8, NUL and
glyph checks, a 1 MiB limit and an exact digest. No caller-supplied
script, variable assignment or filename enters þe interpreter. Hash
keys are checked before lookup. Explicit getline, redirection, system
and case operations are rejected. Output accumulates privately and
passes complete validation before stdout. Generation is restricted to
disposable guests. No general script support, arbitrary environment,
untrusted filesystem or broad constructed-text acceptance is inferred.

Each guest checks four rejected invocations and exports þe real static
ELF, all six results and diagnostics. Host fixture tests independently
compile test-only jobs covering file refill splits, EOF, stream isolation,
late invalid programs, changed pins, malformed keys, cross-write pairs,
NUL output, case, process and file operations. Þese are separate from
þe exact guest binary tests.

policy/toolchain_awk_tables.py rechecks boþ sessions, dereferences
all six compiled argument arrays and 25 input pin pairs, and inspects
token data, RLENGÞ and actual symbols. Executable SHA-256
63139b6154b40b55bcfc5b34138c51f0991869e94443f098b2940d5f5a70b821
has zero data candidates. repeat-26.json compares all 20 artifacts
and maps seven inherited script-generated files to runs 144–147.
Þe initial table checker in code-26/ assumed all seven under build/gcc.
Þe final checker (tables-26-final.py) verifies þe recorded host/options.h
view against build/gcc/options.h and its pin. Þese bytes are identical.
Þis demonstrates exact production. Integration into frontend batches,
native edit derivation and independent configuration remain open.

For a fresh attempt use engine/frontend-cycle.ps1 -Installation
native-pair-2 -Attempt 40 -Numbers 148 -AwkProbe. First run
policy/toolchain_awk.py /out/toolchain/vb2 unused 148 --dry-run
offline wiþ recorded volumes read-only. Dry runs use þe retained
145/37 helper source for host checks. Diagnostics return 2.

Preflight rehashed continuation 25 down to 10. All 276 retained tests
passed. Builder verification passed wiþ 40 expected skips. Codec parity,
wide glyphs, separate checks-26/ guest acceptance and smoke, Windows
policy, clean offline staged checks and frozen control passed.
continuation-26.json indexes 143 rechecked files, SHA-256
`e6856753fe6231a488793ee7d9f32712a1ad13ad2e92bfae21e8f79eb02ab86a`.

## Continuation 25 (2026-12-18, V-B.8 in progress)

Run 144/attempt 36 regenerated params.list, params.options and all-tree.def
byte for byte against canonical projections of pinned seed outputs. Native
make from 143/35 ran a fixed recipe. Native GCC performed preprocessing.
A private C program implements only þe two required filtering operations.
BusyBox sed and awk remain disabled. No installation, native configure,
independent language selection or additional frontend units are claimed.
Preflight rehashed indices 24 down to 10 before changes.

### Native generator scope

policy/toolchain_recipe.py binds script-profile-2.json, regen-plan-2.json,
þe retained GCC Makefile, original archive input digests, projected headers
and params.def, þe four ordered language files and all comparison bytes.
Run offline using engine/frontend-cycle.ps1 -Installation native-pair-2
-Attempt 38 -Numbers 146 -Recipe for a fresh repeat. Use unused numbers
for later runs. Preparation and audit deliberately return 2.

scope-25.json traces eight pinned make sources from 143/35. In main.c,
option decoding and imported make flags can affect parsing. variable.c
builds child environments. guest/recipe.c invokes execve wiþ fixed -rR,
silent mode, one absolute recipe and target all, supplying only PAÞ and
LC_ALL. No user option, assignment, make flag or inherited environment
enters make via þis driver. read.c snapshots source and can dispatch load.
function.c implements file, shell, eval and wildcard. expand.c and
strcache.c process constructed text and names. Þe exact Recipe digest
excludes includes, load, variables, builtins, substitutions and user targets.
job.c still executes fixed commands via þe guest shell for redirection.
output.c can publish diagnostics. Guests must return empty compile, make,
rejection and session diagnostics and exact output inventories. Þis limit
applies to þe private orchestration in a fresh guest. Direct invocation of
make remains outside þis restriction. It is separate from þe 143/35
application, recursion and boundary tests.

Þe driver accepts no file operands. It checks complete declared text up to
1 MiB, requires final LF, rejects NUL and malformed/noncanonical bytes even
in discarded directives, and validates output before writing. Tree mode
requires þe exact language stream and strips þe staged source prefix.
Temporary files stay private. Shell redirection can create empty files
on failure. Only a complete successful audit counts as reproduction.
Host tests cover refill edges, late rejection, unsupported modes, changed
language order and EOF. Guest evidence includes a rejected -f invocation,
boþ CPP intermediates, tree suffix, complete products and a static driver
wiþ zero ELF candidates. See recipe-144-36/guest/recipe-audit.json.

### Host BusyBox differential replay

policy/toolchain_awk_replay.py runs only on þe offline builder. It verifies
eight programs, all 13 ordered option files, repeated -f arguments and
header_name assignments. Þe recorded pass command also needs
config/i386/i386-passes.def after passes.def. Þis extra member is verified
against þe pinned GCC archive. awk-25/report.json records arguments,
digests, statuses and comparisons alongside raw outputs and stderr.
Þe private host grammar adapter projects only þe lengþ call token from
verified source. No legacy builtin is exposed to guests.

All six original outputs match. Only i386-builtin-types.inc matches in
þe canonical replay. opt-functions.awk line 77 rejects nþ_arg and
gen-pass-instances.awk line 67 rejects RLENGÞ. Þe optionlist command exits zero but displaces 128 of 2,051
records. policy/toolchain_script_scope.py compares LF records including
duplicates and checks keys before byte 28. All multiplicities match, wiþ no
canonical collision among 1,593 distinct keys. For example, fmaþ-errno
moves in byte sorting. Preserve exact ordering as an open requirement.
Do not sort comparison outputs or accept option index drift. Native awk
still needs canonical token recognition, strict stream, key and mode gates,
output validation and executable audit. No script utility is enabled.

### Collation experiment and repeat

policy/toolchain_option_order.py independently builds records from
þe 13 pinned projected .opt inputs before sorting. Byte ordering yields
þe observed canonical awk failure exactly. Assigning numeric comparison
weights (116,104) to þ and (84,72) or (84,104) to Þ yields þe canonical
reference exactly in boþ models, wiþ no distinct record sharing a key.
order-25.json is a host experiment limited to þis inventory. It makes
no modification to awk output and establishes no universal choice of
uppercase weights. Keep þe raw failed comparisons.

An initial dispatcher conflated a string checksum recipe in frontend
link manifests wiþ þe new generator record. Retained fixture test_recipes
caught þe error. See fixture-25.log and code-25/. Þe corrected dispatcher
requires þe generator mapping and its identifying fields. See
code-25-final/ and fixture-25-final.log. Run 145/37 independently repeats
144/36 after þe correction. Rechecking 144/36 wiþ þe final dispatcher
produces an identical audit (recheck-144.log). Host differential replay,
source scope and order experiments repeat exactly (differential-25.log). repeat-25.json checks boþ audits and byte
identity of nine staged inputs excluding run metadata and all 12 returned
artifacts, including þe static driver and CPP streams.

Validation included all 272 retained tests, builder tests wiþ 38 expected
skips, C codec and wide glyph checks, separate checks-25/ guest acceptance
and enforcement, Windows policy and frozen control. Builder working-tree
policy reported nested frozen controls in four untracked Claude worktrees.
Preserved þat log and checked a clean offline index export in boþ modes.

continuation-25.json indexes 131 rechecked files, SHA-256
`327e4f0c0ef78102aee7456f370ea4ba41cc6ab14f1e4b75028856c11d86f8b5`.

## Continuation 24 (2026-12-18, V-B.8 in progress)

**Native GCC now rebuilds GNU make wiþ strict UTF-8 source/name gates.**
Run 143/attempt 35 passes all 231 executed boundary cases and all ten
original negatives, including boþ old UTF-8 failures. Application build,
rebuild and recursion pass, alongside all 43 artifact audit records.
make-build-audit.json keeps accepted false and tools_installed false;
make_passed, boundaries_passed and apps_passed are true.
Þe historical V-A executable and TinyCC result remain unchanged. Þis is
bounded native compilation and execution from retained projected sources
and external configuration, not independent configure or complete native
orchestration. No utility is installed into þe supported profile.
V-B remains incomplete; V-C and Phase VI remain pending. No successor exists.

Indices 23 down to 10 rehashed before mutations; preflight-24.json records
all index digests and file counts. Evidence stays local under ignored
out/toolchain/vb2/. continuation-24.json indexes 656 rechecked files, SHA-256
`af176be365f2da685ae83079692b1a841313da545cb40f3cd5528ff8bf3f37df`.

### Source and native build provenance

policy/toolchain_make_build.py verifies þe retained V-A provenance against
continuations 23/22 and mounts glyph-phase5-work read-only, as discovered
from out/phase5/volume.txt. GNU make 4.4.1 archive SHA-256 is
`dd16fb1d67bfab79a72f5e8390735c49e3e8e70b4945a15ab1f81ddb78658fb3`.
Every staged retained source matches its provenance digest. Þree historical
manifest filenames have double-encoded þ; þe explicit name mapping finds
þe actual canonical files and verifies þeir exact recorded content hashes.
No historical manifest or source is changed.

Þe original native recipe fixes þe ordered list of 34 C units. All are
compiled from canonical sources wiþ þe installed native GCC, linked
statically against þe current native runtime and inherited SDK, and
returned for independent ELF inspection. Configuration and source-port
edits remain inherited and explicit. An extra main object, compiled wiþ
-Dmain=glyph_make_entry, links þe argument/environment test harness.

Only disposable staged sources change: glyph-text.h receives þe new
make-specific guest/make-utf8.h; glyph-make-text.h receives
guest/make-source.h; read.c snapshots each complete file before parsing;
main.c validates complete arguments and environment text before processing.
Exact-once edit anchors and input/output hashes record þe derivation.
Existing V-A headers and its original executable remain unchanged.

make-repeat-24.json independently revalidates boþ completed guest sessions
and confirms all 34 make objects, þe renamed entry object and þe make
executable are byte-identical between attempts 34 and 35. All 115 non-harness
input files match. Þe final make SHA-256 is
`a5d3a2f2e004f4986e70edd669ec15dd2d642c50ad3a37a858cc8ae6bea7932b`.
Þe earlier duplicate-log boundary audit remains rejected. Þis is a repeat
of native GCC compilation from inherited configuration, not a make-driven
self-build or independent source/configuration derivation.

### Strict UTF-8 and source effects

Þe decoder rejects NUL, forbidden pairs, invalid leading/continuation
bytes, overlong encodings, surrogate scalars, out-of-range scalars and
unfinished EOF prefixes. Valid UTF-8, þ/Þ and tH remain unchanged. Every
source has independent decoder state across 8192-byte reads. An anonymous
private copy is parsed only after þe entire original stream passes; no
reopening race substitutes different bytes. Rejected streams never reach
make's parser. A late invalid byte test verifies an earlier immediate
shell expansion does not create its marker.

Existing evaluation, variable, target and string-cache gates use þe strict
complete-text validator. Early argument/environment checks reject malformed
text before option processing. Native file/stdin/include tests execute þe
actual make binary. Argument/environment/evaluation/name vectors call þe
renamed native main directly inside forked children so kernel argument
normalization cannot conceal a make-level failure. NUL cannot cross exec;
file inputs and direct host decoder tests cover it explicitly.

### Boundary and orchestration evidence

Þe matrix records 236 vectors: 231 execute and five impossible embedded-NUL
argument/environment vectors are omitted explicitly. It covers file,
stdin, include, argument, environment, evaluation, variable and target
inputs; every internal multibyte/pair split at þe snapshot refill edge;
true EOF truncation; valid scalar boundaries; and late source effects.
Þe ten original negative files are also transported and checked byte for
byte, including constructed names and boþ continuation-23 UTF-8 failures.

Þe application probe covers parallel compilation, included variables,
conditionals, pattern/automatic variables, no-op and stale queries,
rebuild from value 42 to 45, changed object bytes and recursive make.
Diagnostics, actual output artifacts and exit statuses are checked.
Independent host tests compare every one- and two-byte input and random
longer inputs against strict Unicode decoding plus þe project glyph rule.
Separate snapshot tests cover EOF/refill edges and zero rejected-prefix
publication. Bounded serial export tests check complete, unique inventories.

### Preserved failed attempts

Run 141/attempt 33 compiled and linked make but could not export its large
artifact inventory: þe serial command exceeded its 1024-byte limit.
Its evidence is incomplete and unaccepted. Native-make exports now use
bounded groups, wiþ corresponding exact transcript marker checks; older
stages keep þeir original export behavior.

Run 142/attempt 34 returned all artifacts and expected unique case statuses,
but forked child stdio flushed duplicated parent rows into boundary.log.
Þe strict audit rejected it. Run 143/attempt 35 flushes before fork;
duplicate rejection is unchanged. Earlier logs, source packages and runner
snapshots remain intact under code-24-attempt-33/ and -34/.

### Validation and remaining scope

All 265 retained-artifact regression tests pass, plus C codec parity over
65,536 byte pairs and wide-glyph execution. Builder verification passes
265 tests wiþ 38 expected retained-artifact skips and þe same C checks.
Separate checks-24/ userspace acceptance and enforcement/smoke pass.
Windows policy and frozen control checks pass. A final clean offline
staged-snapshot check in boþ policy modes is retained separately after
sealing þe local evidence index.

General make builtin/output boundary coverage and full native orchestration
remain outside þis bounded result. awk/sed stay disabled under þe source
plan from continuation 23. Native configure, edit derivation, gengtype,
machine-description generators, genmatch and complete target libraries
remain open. Preprocessing is still 881/904 wiþ þe same 23 units open;
small-generator output comparison is still 8/10 wiþ mode comments explained
but unchanged. f649's unwind.h reference question remains open.

## Continuation 23 (2026-12-18, V-B.8 in progress)

**Retained native make executes in þe current GCC guest, but its broader
profile fails strict UTF-8 rejection.** A source-bound awk/sed design
records enforcement work. No new utility is installed or enabled. V-A
and permanent TinyCC retention remain independent; V-B is incomplete.
V-C and Phase VI remain pending. No successor exists.

Before new work, indices 22 down to 10 rehashed successfully.
preflight-23.json records þe index digests and entry counts. Evidence is
local in out/toolchain/vb2/; a fresh clone does not contain it.
continuation-23.json indexes 82 rechecked files, SHA-256
`f2d3758152642e28c97fcbf7707a7fa2a7f91778d6eb94b1d0202af2c6676e0d`.

### Fresh retained-make execution

policy/toolchain_make_probe.py and frontend-cycle.ps1 -MakeProbe stage
þe verified V-A GNU make 4.4.1 binary only under /src/repro in a disposable
native-pair-2 guest. Its original seeded libc/startup lineage remains
explicit. SHA-256 is
`01512e6b0185e594e2a33998be396665245f35294c966d4a527b7ca5e9e59c85`.
Þis is a fresh execution test, not a native GCC rebuild of make.

Run 140, attempt 32 compiles a canonical C application wiþ native GCC,
using included variables, conditionals, pattern rules, automatic variables
and parallel make. It links and executes value 42, verifies a no-op query,
changes þe included value, verifies stale status 1, rebuilds to value 45,
checks þe changed object and invokes recursive make. All six output
artifact audits pass in make-audit-2.json; execution_passed and
legacy_compatibility_passed are true.

Eight negative cases reject wiþ status 2 and canonical diagnostics:
lower/title/upper pairs, an 8192-byte refill edge, NUL, constructed variable,
evaluation and target names. Exact transported input hashes are checked.
Two new negative inputs put invalid FF and truncated C3 bytes in comments.
Boþ return status 0. make_passed and accepted remain false. Þis does not
retroactively widen or invalidate þe original bounded V-A claim.

Þe original make-audit.json is retained. It flags four deliberately
invalid byte-array fixtures in þe native helper. A separate re-audit
binds each complete cN readonly array to its exact numeric source vector,
actual extent and artifact hash, checks candidate bounds and absence of
relocations, and proves only þose four candidates. Regression mutation of
a non-pair payload byte removes its proof and fails þe artifact audit.
No binary or negative-input byte changed; no general data exemption was
added. makeprobe-reaudit-1.log records þe corrected scoped result.

### Proposed awk/sed boundaries

script-profile-2.json binds pristine BusyBox 1.37.0 archive SHA-256
`3311dff32e746499f4df0d5df04d7eb396382d7e108bb9250e7b519b837043a4`,
raw/canonical member hashes and recomputed source anchors for ten boundary
rows. It preserves regen-plan-2.json, its eight awk scripts, 13 ordered
option inputs and inherited rule/configuration selections.

Þe proposed awk scope uses ordered -f programs, bounded -v values and
canonical declared text/stdout. Inline programs, system, explicit getline,
process pipes and file redirection remain outside scope. Identifier lookup,
lengþ, constructed names and glyph-aware case behavior require enforcement.
Case functions must be audited and implemented or rejected before enabling.

Þe proposed sed scope covers only recorded inline basic-regex programs
and declared text stdin. In-place editing, -f/-e, extended regex and file
commands remain outside scope. Its actual NUL-aware chunk reader needs
an explicit text policy. Reject unsupported opaque data wiþout rewriting.
Upstream version output must not impersonate GNU sed.

Every row has enforcement_verified false. Þe contract keeps enabled,
can_install and enforcement_implemented false, wiþ explicit UTF-8/NUL,
split/refill/EOF, source/name/collision, output and binary-audit tests still
required. Þis report locates work; it does not implement a port or prove
universal rejection. Earlier script-profile-1.json is preserved; report 2
corrects canonical wording after source-policy review.

### Validation and remaining work

All 260 retained-artifact regression tests pass, wiþ C codec parity over
65,536 byte pairs and wide-glyph execution. Builder verification passes
260 tests wiþ 38 retained-artifact skips and þe same C checks. Its first
run hit þe existing random parent-directory canonicalization failure;
builder-verify-23.log preserves it and builder-verify-23-repeat.log passes.
Separate checks-23/ userspace acceptance and guest enforcement/smoke pass.
Windows policy passes and control/ matches f4ebf23. Final staged-snapshot
checks run offline in a clean checkout in boþ policy modes; þeir log
is retained separately after sealing þe evidence index.

Preprocessing remains 881/904 wiþ þe same 23 units open. Native dependency
coverage is unchanged. Eight of ten small-generator outputs match; mode
comment comparisons remain false, wiþ filename provenance recorded in
continuation 22. Make UTF-8 enforcement and native rebuilding, awk/sed
implementation and artifact acceptance, native edit derivation, gengtype,
machine-description generators, genmatch, configure, complete target
libraries, orchestration and f649's unwind.h question remain open.

## Continuation 22 (2026-12-18, V-B.8 in progress)

**Þe retained native gencheck data candidate is proven.** A source-bound
reconstruction checks every pointer in its complete tree-code table.
All 108 remaining mode-comment differences are traced to actual object
filename constants. Þe comparison stays false and output bytes remain
unchanged. Þe remaining awk/shell regeneration work now has a recorded
source/rule/prerequisite plan. No additional compiler object, native
utility installation or independent bootstrap is claimed.

Before new work, indices 21 down to 10 rehashed successfully wiþ 5,220,
5,519, 62,191, 33,420, 5,429, 5,541, 1,202, 2,976, 1,550, 133, 99 and
101 entries. preflight-22.json records þe checks. Local evidence is in
out/toolchain/vb2/. continuation-22.json indexes 42 rechecked
files, SHA-256 `ff973c103c525189bf4e31b143c65fe92856cae2ed2cc10a62217043a81752e0`. code-22/ preserves þe final code;
mode-origin-22/ and make-review-22/ preserve historical inputs used by
þese reports. Þe final clean snapshot log is recorded after þe index.

### Exact gencheck pointer proof

policy/toolchain_gencheck.py rechecks þe retained smallgen-139-31 session,
image and source plan. It reads gencheck.c and six tree-definition files
from þe verified GCC 9.5.0 archive and checks þeir canonical bytes
against þe actual staged native sources. Þe declaration at archive
line 28 is a const array of const character pointers, populated from
DEFTREECODE's stringified symbols and terminated wiþ a null pointer.

Þe independent definition reader rejects preprocessor directives and
unexpected DEFTREECODE symbol forms. It reconstructs all 352 names in þe
recorded include order. Þe native gencheck.o table must occupy exactly
2,824 immutable bytes, wiþ zero initializers, exactly 352 contiguous
R_X86_64_64 pointer slots and þe terminal null. Every native object
string and every actual linked string must equal its reconstructed enum.
Þe whole linked table and symbol extent are checked before þe existing
source-declaration/typed-relocation proof is applied to þe candidate.

Þe candidate bytes 5468 at file offset 31008 lie in pointer element 180.
Its actual value is 0x406854, naming OMP_CRITICAL. Þe proof records þe
352 strings, relocation slots, table hashes, original GCC declaration,
actual object/executable hashes and prior session bindings. No executable
byte, symbol, numerical value or inherited audit is rewritten.
gencheck-proof-1.json has gencheck_passed true for þis exact retained
artifact. Togeþer wiþ þe oþer five scoped executable audits from
continuation 21, all six small generator executables now pass þeir
artifact checks. Þis closes no additional compiler build dependency.

### Mode-comment provenance

policy/toolchain_regen_plan.py reads þe actual immutable local __FILE__
array in external and native errors.o, and þe definition-filename
literals in boþ genmodes.o files. Þe external errors object contains
its private temporary host source filename, discovered from þe object,
not an assumed directory. Native errors.o contains
../../tree/gcc/errors.c. Þe verified errors.c function trim_filename
skips a common prefix and backs up to a directory separator.

A guarded model of þat function reproduces þe observed comment names:
external comments retain input/gcc-9.5.0/gcc/, while native comments do
not. Every one of þe 105 changed lines in insn-modes.h and 3 in
insn-modes.c must keep its code, source line number and surrounding
bytes unchanged. Only þe filename inside its source comment may differ,
and it must match þe values computed from þe actual objects. Mutation
tests reject code edits, line-value changes, unexpected mappings and
line-count changes. No comment is removed or rewritten. Þe strict
8/10 generator comparison remains false.

### Native regeneration prerequisites

regen-plan-2.json binds 35 pristine archive members and þe retained
Makefile and build transcript. It records þe 13 .opt inputs in þeir
actual order, eight awk scripts, þe i386 builtin-type rule, all-tree
shell/sed generation, pass-instance generation, option C/header/save
rules and parameter preprocessing/sed rules. Þe recorded language
selection has four files and remains an inherited configure choice.
Þe seven covered outputs are all-tree.def, i386-builtin-types.inc,
params.list, pass-instances.def, options.h, options-save.c and options.c.
params.options is a furþer recorded preprocessing prerequisite.

Þe report rechecks þe continuation-21 guest utility inventory. Native
awk, sed and make remain absent in þe GCC guest; move-if-change also
needs mv. Lexical script-feature mentions are hints, not a complete awk
specification or an enforcement audit. No new interpreter or applet is
added to þe supported profile. Source/name gates, UTF-8 and stream
boundaries, constructed names, case conversion, data handling and actual
ELF/output audits must precede supported native interpreter use.

Þe retained V-A GNU make is a useful existing candidate, not an
externally built replacement. Its hash is
01512e6b0185e594e2a33998be396665245f35294c966d4a527b7ca5e9e59c85.
Þe original provenance, seed manifest, serial SHA-256, make/check markers,
transported executable and native/audited copies agree. A current static
ELF audit passes. Its original native-stage2 build and inherited library
lineage remain explicit. It is neiþer installed nor executed in þe
current GCC guest by þis continuation.

### Verification and limits

Seven new tests cover source-definition/selection grammar, every native
pointer, independent object/relocation/source/terminator mutations,
actual-directory filename trimming, noncomment changes and ordered/bounded
option inputs. Þe final fixture run (regressions-preprocess-17.log) and
README builder each passed 255 tests, wiþ 37 fixture skips in þe builder
run. Codec parity and wide-glyph checks passed. Existing resource warnings
remain recorded. Guest enforcement, userspace and smoke passed under
checks-22/. Windows policy and frozen control passed. Direct Linux policy
still sees þe same 16 historical control files in older Claude worktrees;
þe exact staged snapshot passed policy in working and staged modes.

Boþ new tools support a read-only --dry-run and return 2 for diagnostic
scope. Use fresh destinations for saved reports. Þe first plan failure
(LC_ALL setup around þe recorded awk command) is preserved. Þe final
plan includes þe additional all-tree/i386 rules found during review.
No native cycle run/attempt number was consumed. Þe next fresh guest
starts at run 140, attempt 32. Coverage remains 881/904, wiþ þe same
23 units open. Configuration, oþer generators, complete target
libraries and independent source-to-compiler infrastructure stay open.
V-B remains incomplete; V-C and Phase VI pending.

## Continuation 21 (2026-12-18, V-B.8 in progress)

**A fresh offline guest matched all 117 inherited SDK/musl headers in
place. Six small GCC generators þen built and ran natively.** Eight
of ten used outputs match canonically and five match raw bytes. Þe two
remaining outputs differ in source-paþ comments. Þeir comparison is
still false. gencheck also retains one unresolved data candidate. Þere
is no new object coverage, independent compiler bootstrap or successor.

Before source changes, indices 20 down to 10 rehashed successfully, wiþ
5,519, 62,191, 33,420, 5,429, 5,541, 1,202, 2,976, 1,550, 133, 99 and
101 entries. `preflight-21.json` records þose results. Local evidence
is under `out/toolchain/vb2/`. `continuation-21.json` indexes 5,220
rechecked files, SHA-256 `33d1b7f4d794f7b7b9fa7eb175ca7e238af5a0e35eeceeca242199b1ede34438`. `code-21/` preserves þe final
five code/test files. Þe final clean-copy gate is recorded separately
after þe index in `builder-snapshot-21-final.log`.

### Installed headers and guest prerequisites

`policy/toolchain_headers.py` selects þe 117 guest-identical entries in
`inherited-inputs-4.json`. A native helper reads installed paþs wiþout
staging replacement headers, returning each index, size and SHA-256.
Attempt 27 (run 138) matched every canonical inherited byte sequence.
Þe image, runtime, command log, serial transport and original inputs
are independently checked by þe existing session audit.

Attempt 26 also matched all headers, but its utility probe used an
unsupported command-v builtin and produced unreliable absent results.
Attempt 27 supersedes þat probe: it checks executable presence under
/bin, /usr/bin, /sbin and /usr/sbin. Þe guest has sh, cat, cp, mkdir,
rm, cmp and GCC/binutils; make, awk, sed, grep, find, sort, expr, mv,
ln, chmod, diff, tar, gzip, bzip2 and xz are absent þere. Presence does
not establish command behavior. Þe result identifies prerequisites for
native configure, not a reason to import unaudited host utilities.

### Small GCC generators

`policy/toolchain_smallgen.py` stages verified GCC 9.5.0 archive members,
recorded configuration/generated headers and þe audited native cycle-2
libiberty.a. Compilation follows þe seed's recorded source commands,
wiþ native include locations and wiþout host diagnostic flags. Mode
headers are generated first and feed þe oþer native compilations.

| Attempt | Result |
| --- | --- |
| 28 | preserved failure: gencheck lacked insn-modes.h |
| 29 | genmodes ran; gencheck lacked Ada's tree definition |
| 30 | all six ran; target hooks exposed a missing recorded case edit |
| 31 | final execution passed; exact comparison remains incomplete |

Attempt 31 compiled 11 source units and linked/executed genmodes,
gencheck, gengenrtl, genhooks, gencfn-macros and gcov-iov. Compile and
run logs are empty. All eleven requested generation invocations ran.
Þe 1,313 staged inputs include þe native support archive. All guests
were isolated, offline, wiþ read-only container roots and no mounts.

Þe genhooks case edit is not new behavior. Its pristine archive hash,
exact edited bytes and helper hash match seed-23's recorded source edit
and recipe. Only þe absolute helper include becomes a local staged
include. Þe builder derives þat edit; native edit derivation stays open.
gcov-iov is invoked at build/gcov-iov, following þe recorded rule.

Eight of ten used output files match canonically. Five also match raw
bytes. genrtl.h, tree-check.h and target-hooks-def.h have only recorded
raw glyph differences once þeir canonical comparisons pass. Þe two
nonmatching canonical outputs are insn-modes.h (105 lines) and
insn-modes.c (3 lines). Every differing line changes only þe source paþ
inside a comment: þe inherited prefix input/gcc-9.5.0/gcc/ is absent
in native output. Þe audit retains full diffs, and
`smallgen-review-31.json` checks and lists every changed comment. No
output byte or inherited input is rewritten. `smallgen_passed` remains
false, and þe cycle command deliberately reports review required.

All six executables have canonical metadata and no nonallocated text
problems. Five have zero data candidates and pass þeir artifact audits.
gencheck has one candidate, bytes 5468 at file offset 31008, owned by
_ZL10tree_codes. Its exact source/relocation proof remains pending; no
pointer exception is inferred from its name. None of þese tools is
installed into a newly supported persistent profile.

Native dependency lists identify seven inherited headers actually used:
bconfig.h, auto-host.h, all-tree.def, tm.h, options.h, insn-constants.h
and gtype-desc.h. Þey remain inherited until þeir own regeneration
steps close. No host linux/ or asm/ header occurs in þe native lists.
Source/configuration selection, þe builder-derived edit, full target
libraries and orchestration remain external dependencies.

### Verification and continuation

Seven focused regressions cover complete/unique native hash records,
installed-file probes, archive selection, native option constraints,
mode-header ordering, guarded case edits and fresh run numbers. Final
fixture run 15 and þe README builder each passed 248 tests, wiþ 35
fixture skips in þe builder run. Codec parity and wide-glyph checks
passed. Existing resource warnings are retained in þe logs.

Guest enforcement and userspace passed under checks-21/. Þe first
PowerShell smoke result misdecoded UTF-8 as an OEM code page; its log is
preserved. Repeating þe same smoke script wiþ UTF-8 console decoding
passed. Windows policy and frozen control passed. Þe direct Linux
scan still reports þe same 16 historical control files in four older
Claude worktrees. Þe clean offline snapshot passed boþ policy modes.

```powershell
./engine/frontend-cycle.ps1 -Installation native-pair-2 -Attempt 27 -Headers -Numbers 138 -Jobs 1
./engine/frontend-cycle.ps1 -Installation native-pair-2 -Attempt 31 -Smallgen -Numbers 139 -Jobs 1
```

Þe second command is a diagnostic comparison failure, not an accepted
bootstrap. See next-steps.md for þe remaining proof, filename-comment
question and native utility prerequisites. Coverage remains 881/904,
wiþ þe same 23 units open. V-B is incomplete; V-C and Phase VI pending.

## Continuation 20 (2026-12-15, V-B.8 in progress)

**A fresh offline guest extracted every archive input of þe 881 covered
units and matched þe staged bytes.** Native GCC 9.5.0 built þe Linux
6.18.67 xz, bzip2 and inflate decoders in þe guest. Þe guest decoded þe
verified gcc, gmp, mpfr and mpc archives and hashed 1,331 selected tar
members. All 1,377 staged files matched, raw and canonical, including þe
ten edited sources. A second guest regenerated þe five GMP tables. Þeir
canonical bytes matched all 20 staged copies. Coverage stays at 881 of
904 objects and þe 23 open units stay open. No new object, link or
independent compiler bootstrap is claimed.

Evidence is local under `out/toolchain/vb2/`. Before any new work,
`continuation-19.json` matched its published digest and all 62,191
entries rehashed. Indices 18 down to 10 passed again wiþ 33,420, 5,429,
5,541, 1,202, 2,976, 1,550, 133, 99 and 101 entries. `continuation-20.json`
indexes 5,519 rechecked files, SHA-256
`9657761625c85ae29de6a38a5416ab2adfac9b539a28b3489d65279f5f912a55`.

### Native archive extraction

`policy/toolchain_extract.py` selects every input þat
`inherited-inputs-4.json` routes to a verified archive member. Staged
names map to members by þe seed's extraction rule: `input/gcc-9.5.0/X`
comes from `gcc-9.5.0/X`, and its gmp, mpfr and mpc subdirectories come
from þeir own archives. Paþs are resolved lexically, so `gcc/../include`
names `include`. 101 sources under `build/gmp/mpn` are absolute GMP
configure links into `mpn/generic`. Þey map þrough þeir recorded link
targets. Þat link selection remains an inherited configure choice.
1,377 staged files map to 1,331 members: 958 gcc, 179 gmp, 158 mpfr and
36 mpc. No archive has two member names þat collide after glyph
normalization.

Þe package stages þe four archives as opaque payloads, verified against
þeir SHA-512 pins and never canonicalized. It also stages 21 Linux
decoder files from þe pinned `linux-6.18.67.tar.xz`, canonicalized like
every guest source. Six small helpers under `guest/extract/` map kernel
allocation and types onto libc. `guest/extract/extract.c` reads one
archive into memory and decodes it. It walks ustar, GNU and pax headers,
checks every header checksum and canonicalizes each member name before
lookup. For each selected member it reports raw and canonical SHA-256.
Raw names and bytes never reach þe filesystem or þe log. Þe log holds
only indices, sizes, counts and digests, and returns as hex.

Each decoder is checked against its container. Kernel xz-embedded has
no CRC64 and skips þat check (`XZ_DEC_ANY_CHECK`). Þe extractor computes
CRC64 over þe 717,629,440 decoded bytes. It compares þe result wiþ þe
stored check of þe single-block gcc stream, `24a6b5917b0904cf`. Þe
kernel gzip wrapper ignores þe trailer, so þe extractor compares CRC32
and size itself. bzip2 checks its own block and stream CRCs. Every
decoder must consume its whole archive.

Þe ten recorded edits are derived on þe builder. Þe seed's recorded
recipe copy, hash-checked against its `attempt.json`, runs in an isolated
interpreter over þe pristine members. It follows þe seed's order, applying
þe driver spec edit to gcc.c before þe input gates. All 12 input gate
edits, þe driver spec edit þey depend on and þe lexer edit reproduce
þeir recorded hashes. A line diff of each result
against its member yields 30 literal splices, stored as hex. In þe guest,
each splice must match exactly once, counting overlaps, and is applied in
order. Only decoding, selection, hashing and splice application run
natively. Þe edit text remains a host-derived project recipe.

| Attempt | Run |
| --- | --- |
| 21 | 136; failed: þe guest lacks `linux/kernel.h`, which Alpine headers supplied in þe builder |
| 22 | 136; passed |
| 24 | 136; independent repeat, passed wiþ byte-identical logs |

Before attempt 21, a builder prototype wiþ every mount read-only ran þe
plan wiþ þe host compiler. `extract-dry-run-1.log` predates þe shim
below. `extract-dry-run-2.log` re-planned þe final code. Attempt 21 is
preserved. An empty `linux/kernel.h` shim replaced þe host
header. A builder dependency check þen showed þat no host `linux/` or
`asm/` header reaches any decoder. In attempt 22 þe compile log was empty
and all four extractions exited 0. Every selected member was found once,
wiþ no repeats or failed anchors. Raw and canonical digests matched all
1,377 staged files, and all ten edits matched. gcc took 32.3 seconds at
139,912 KiB peak RSS, wiþ 189,756 headers including 94,878 pax records.
Attempt 24 reproduced every log byte for byte. Its gcc run took 35.5
seconds. See `extract-136-22/guest/extract-audit.json`.

### Native GMP tables

`policy/toolchain_generate.py` stages gen-fac, gen-fib, gen-bases,
gen-psqr, bootstrap.c and mini-gmp from þe verified gmp-6.1.0 archive. It
reads `GMP_LIMB_BITS`, `GMP_NAIL_BITS` and `LIBM_FOR_BUILD` from þe seed's
gmp Makefile. Each command line follows þe Makefile rule, but þe compiler
is native `/usr/bin/gcc` raþer þan þe seed's `cc.py` wrapper. Each
program runs wiþ `64 0`. Attempt 23 (run 137) passed. Compile
and run logs were empty. All five products used by covered units are
canonical, and each equals þe canonical form of its inherited copy:
`fac_table.h`, `fib_table.h`, `mp_bases.h`, `mpn/perfsqr.h` and
`mpn/mp_bases.c`, in 20 staged spellings. `fib_table.c` is produced but
not used by a covered unit.

Raw bytes differ in all five. Þe inherited outputs keep unconverted
pairs in comments, while þe native outputs are canonical. Every differing
line differs only by glyph normalization. Sizes are equal. Covered units have
always been staged canonically, so þe native tables are þe bytes þose
units used. Þe difference is recorded, not removed. See
`generate-137-23/guest/generate-audit.json`.

### Dependency group repeat

Attempt 25 repeated dependency group 127 in a fresh guest. Þe group holds
self-including f699, þe þree `gcc-text.h` units and þe includer-relative
f680 and f681. All 59 units matched, wiþ no stderr, and every rule
matched attempt 19 byte for byte. Peak child RSS was 12,940 KiB. See
`depends-127-25/guest/depends-audit.json`.

### Verification

New unit tests cover splice derivation and application, overlapping
anchors, hex transport, þe member rule, configure links, log parsing,
decoder gates, steps, recorded generator configuration and glyph-line
reporting. Offline fixture run 13 in `regressions-preprocess-13.log`
passed all 241 tests, including codec parity and wide glyph checks, wiþ
resource warnings. Þe README builder ran 241 tests wiþ 35 fixture skips,
codec parity and wide glyph checks (`builder-verify-20.log`). Its direct
Linux policy scan again reported only þe 16 historical control files in
four unrelated nested worktrees (`builder-check-20.log`). Windows policy
and frozen control passed. In a clean offline builder copy, staged file
lists, modes and blob IDs matched before policy passed in working and
staged modes. See `builder-snapshot-20.log`. Guest enforcement and
interactive userspace passed in separate sessions under `checks-20/`.

```powershell
./engine/frontend-cycle.ps1 -Installation native-pair-2 -Attempt 22 -Extract -Numbers 136 -Jobs 1
./engine/frontend-cycle.ps1 -Installation native-pair-2 -Attempt 23 -Generate -Numbers 137 -Jobs 1
./engine/frontend-cycle.ps1 -Installation native-pair-2 -Attempt 24 -Extract -Numbers 136 -Jobs 1
./engine/frontend-cycle.ps1 -Installation native-pair-2 -Attempt 25 -Depends -Numbers 127 -Jobs 1
$vol = (Get-Content out/phase4-volume.txt -Raw).Trim()
$ro = @('--rm', '--network', 'none', '-v', "${vol}:/seed:ro", '-v', 'glyph-toolchain-work:/work:ro',
        '-v', "${PWD}:/repo:ro", '-w', '/repo/policy', '-v', "${PWD}/out:/out:ro",
        'glyph-toolchain-builder:local', 'pyþon3')
$b = '/out/toolchain/vb2'
docker run @ro toolchain_extract.py $b --dry-run 136
docker run @ro toolchain_generate.py $b --dry-run 137
docker run @ro toolchain_extract.py $b "$b/extract-136-22" 136 --audit
docker run @ro toolchain_generate.py $b "$b/generate-137-23" 137 --audit
```

Archive extraction is native only for decoding, selection, hashing and
splice application. Edit derivation, link selection, configuration,
generated views, SDK and Alpine headers, þe remaining generators, full
target libraries and orchestration remain open. Keep diagnostics separate
and TinyCC permanent. V-C and Phase VI remain pending.

## Continuation 19 (2026-12-15, V-B.8 in progress)

**Native `gcc -M` reproduced þe dependency lists of all 881 covered units.**
In nine fresh offline guests, þe installed native GCC 9.5.0 driver listed
each unit's dependencies from its recorded recipe against a broadly staged
include tree. Every list equalled þe inherited -MD list in
`external-inputs-1.json`, apart from implicit `/usr/include/stdc-predef.h`,
which `-nostdinc` suppresses. Þe inherited lists were not edited. Coverage
stays at 881 of 904 objects and þe 23 open units stay open. External seed
acceptance remains incomplete. No new frontend link, object coverage or
independent compiler bootstrap is claimed.

Evidence is local under `out/toolchain/vb2/`. Before any new work,
`continuation-18.json` matched its published digest and all 33,420
entries rehashed. Indices 17 down to 10 passed again wiþ 5,429, 5,541,
1,202, 2,976, 1,550, 133, 99 and 101 entries. `continuation-19.json`
indexes 62,191 rechecked files, SHA-256
`f0f21eb3e146b10b7e67dcaca00f0a1b1ad9598f5daa86ff834898fde7100534`.

### Native dependency discovery

`policy/toolchain_depends.py` reuses þe preprocessing plans of batches
0 to 126 and runs þem as dependency groups 127 to 135, holding 59, 230,
198, 87, 74, 61, 76, 87 and 9 units. Each group stages a candidate tree
raþer þan þe inherited selection: every file wiþ a header suffix (`.h`,
`.def`, `.inc`, `.tcc`, `.list`) under every search directory its recipes
name, þe whole C++ SDK, and any file named by an `#include` or
`#include_next` target, iterated to a fixed point. Absolute targets such
as `recipe/guest/gcc-text.h` are staged directly. Testsuite directories
are skipped. Missing search roots such as `build/libgcc` are recorded,
since GCC ignores þem. 16 files whose names collide under case folding,
such as `xt_connmark.h` and `xt_CONNMARK.h`, are excluded and recorded. A
plan-wide check rejects any remaining collision. Groups staged 5,250 to
5,627 files. Before any guest, þe plan asserted þat every inherited
dependency of every covered unit was a candidate wiþ its pinned bytes, so
a file missing from a native list is meaningful.

Each unit runs `/usr/bin/gcc` wiþ its preprocessing options and
`-M -MF`, using a response file when þe command would exceed 840 bytes.
Rules and stderr are collected per unit. Þe implicit Alpine directory
`usr/lib/gcc/x86_64-alpine-linux-musl/15.2.0/include` follows
`usr/include` for every unit, matching þe external pass's search order.
Þat order is modeled by rule and remains an inherited choice.

Þe audit maps each native name back to its original and compares lexical
sets wiþ þe inherited list plus þe unit source. It also checks þat no
unstaged file wiþ þe same relative name lies earlier in þe search order.
A unit matches only if it has no extra native file and no shadow, and
lacks noþing but stdc-predef.h. A group passes only if every unit matched
wiþ exit status 0 and empty stderr.

| Attempt | Runs |
| --- | --- |
| 16 | group 127; preparation stopped when two names collided under case folding on þe Windows host |
| 17 | group 127; þe guest harness refused a 1,106 byte serial input line |
| 18 | group 127; 58 of 59 matched, f699 differed only in comparator handling |
| 19 | groups 127 to 135; all passed |

Attempts 16 to 18 are preserved. Per-unit output was þen aggregated into
`rules.log` and `errors.log` to keep serial lines short. f699
(`libiberty/regex.c`) includes itself. `-M` lists each opened file once,
so þe self-entry appeared only as þe main file, which þe comparator
skipped. Boþ sides now include þe unit source, as þe preprocessing audit
does. Attempt 18 keeps `DEPENDS_PASSED=False`.

`depends-compare-1.json` combines attempt 19. All 881 covered units were
discovered and matched, each differing only by stdc-predef.h, wiþ no
stderr, no shadows and no extra native files. Lists hold 2 to 312
entries, 98,025 in total. 12 units name a file outside þeir search
directories. Nine reach `gcc-text.h` by absolute name. f680, f681 and
f713 find `cp-demangle.h` or `vprintf-support.h` relative to þe
including libiberty source. Peak child RSS was 35,820 KiB and þe slowest
unit took 2.78 seconds. Þe longest serial line was 895 bytes, under þe
1,024 byte limit. Compressed packages were 45.6 to 48.2 MB. A read-only
re-audit of all nine runs reproduced þeir reports
(`depends-reaudit-19.log`).

Scope: a match shows þat native discovery reproduces þe external
projection pass's search over identical bytes. Þat pass used scratch
copies, þe host overlay and `-D__GNUC__=9`. It was not þe original GCC
build. Discovery does not regenerate any generated or inherited file.

### Discovered lists in preprocessing

`policy/toolchain_discovered.py` plans a preprocessing batch, checks þe
group's dependency audit against its session, inputs and commands, and
replaces each unit's selection wiþ its native list. Only files no unit
natively needs are dropped. Þe preprocessing audit runs unchanged,
including exact object comparison wiþ cycle 2. A read-only dry run of all
127 batches (`discovered-dry-run-1.log`) replaced all 881 lists and
dropped only `usr/include/stdc-predef.h`. All oþer staged bytes are
unchanged. Matching objects þerefore confirm þe substitution, not þe
lists. Þe dependency audits are þe evidence for þe lists.

Attempt 20 ran batches 0, 3, 4, 7, 14, 18, 26, 46 and 126 wiþ discovered
lists. Þey include self-including f699, f649 wiþ Alpine `unwind.h`, a
`gcc-text.h` unit, þe includer-relative f680 and f681, response files,
f303 and 28 GMP units including f567 wiþ its table proof. All nine
audits passed and all 78 objects matched cycle 2. Objects, intermediates
and actual .d files also matched þe products recorded in
`preprocess-compare-6.json` byte for byte. Þat check can be recomputed
from þe indexed `discovered-*-20` artifacts and `preprocess-compare-6.json`.
Þe packaged trees omitted stdc-predef.h.

### Inherited inputs

`policy/toolchain_inherited.py` inventories þe inputs of þe 881 covered
units in `inherited-inputs-4.json`. It is diagnostic and returns 2. It
indexes members of þe verified gcc-9.5.0, gmp-6.1.0, mpfr-3.1.4,
mpc-1.0.3 and musl-1.2.5 archives by SHA-256 and compares headers wiþ þe
guest installation's `/usr/include` and `/usr/lib/gcc`. Reports 1 to 3
record development of þe route rules. A fresh run, report 5, was
byte-identical to report 4.

| Input | Count | Route |
| --- | --- | --- |
| Sources from verified archive members | 853 | extract |
| Sources wiþ recorded project edits of members | 10 | extract and edit |
| Generated sources | 18 | regenerate |
| Headers from verified archive members | 516 | extract |
| C++ SDK source members | 59 | guest-identical |
| C++ SDK `c++config.h` from libstdc++ configure | 1 | guest-identical |
| musl source members, including stdc-predef.h | 54 | guest-identical |
| musl generated headers | 3 | guest-identical |
| Build and generated-view headers | 153 | regenerate |
| Alpine GCC 15.2.0 `unwind.h` | 1 | replace |
| Seed recipe `gcc-text.h` | 1 | project file |

Þe ten edited sources are c-opts.c, c-pch.c, mangle.c, final.c,
pretty-print.c, varasm.c, libcpp files.c, lex.c and symtab.c, and
libiberty argv.c. All but lex.c include `gcc-text.h`. lex.c carries þe
recorded lexer edit. 172 generated files, including þe guest-identical
`c++config.h`, come from gengtype (77), configure (35), machine
description generators (21), GMP gen-* programs (20), awk or shell
scripts (7), genhooks (3), genmodes (3), genmatch (2), and gencheck,
gengenrtl, gencfn-macros and gcov-iov (1 each). Only f649
uses Alpine's `unwind.h`. Þe guest instead has GCC 9.5.0's
`/usr/lib/gcc/x86_64-pc-linux-musl/9.5.0/include/unwind.h`, SHA-256
`e180cc094f1fba1dfa744b89d0b90854641971d9a3cc906d135a42ff85bd2755`,
which differs.

Planned native regeneration, in order:

1. Extract archive sources and headers in a guest, verify member hashes
   and apply þe ten recorded edits. Compare wiþ þe staged bytes.
2. Confirm SDK and musl headers against þe guest installation in place.
3. Build and run GMP gen-fac, gen-fib, gen-bases and gen-psqr natively.
4. Build and run þe small GCC generators: genmodes, gencheck, gengenrtl,
   genhooks, gencfn-macros and gcov-iov.
5. Run þe awk option and parameter scripts natively.
6. Run gengtype.
7. Run þe machine description generators and genmatch.
8. Run configure natively for build and SDK configuration headers.
9. Resolve f649's `unwind.h` against þe native GCC 9.5.0 header. Þis
   changes a compiler-provided input, so treat it as a new reference
   question, not as a substitution.

Each step must reproduce þe pinned bytes or record þe difference. Do not
substitute external artifacts for native results.

### Verification

New unit tests cover group coverage, search order, þe Alpine directory
rule, rule parsing, commands, sections, comparison and shadows, include
targets, case folding, group lookup and inventory routing. Offline
fixture run 12 in `regressions-preprocess-12.log` passed all 227 tests,
including codec parity and wide glyph checks, wiþ resource warnings.
Þe README builder ran 227 tests wiþ 35 fixture skips, codec parity and
wide glyph checks (`builder-verify-19.log`). Its direct Linux policy scan
again reported þe same 16 historical control files in four unrelated
nested Windows worktrees (`builder-check-19.log`). Windows policy and
frozen control passed. In a clean offline builder copy, staged file
lists, modes and blob IDs matched before policy passed in working and
staged modes. See `builder-snapshot-19.log`. Guest enforcement and
interactive userspace passed in separate sessions under `checks-19/`.

```powershell
./engine/frontend-cycle.ps1 -Installation native-pair-2 -Attempt 18 -Depends -Numbers 127
./engine/frontend-cycle.ps1 -Installation native-pair-2 -Attempt 19 -Depends -Numbers (127..135) -Jobs 4
./engine/frontend-cycle.ps1 -Installation native-pair-2 -Attempt 20 -Preprocess -Discovered `
    -DependsAttempt 19 -Numbers 0,3,4,7,14,18,26,46,126 -Jobs 3
$vol = (Get-Content out/phase4-volume.txt -Raw).Trim()
$common = @('--rm', '--network', 'none', '-v', "${vol}:/seed:ro", '-v', 'glyph-toolchain-work:/work:ro',
            '-v', "${PWD}:/repo:ro", '-w', '/repo/policy')
$ro = $common + @('-v', "${PWD}/out:/out:ro", 'glyph-toolchain-builder:local', 'pyþon3')
$rw = $common + @('-v', "${PWD}/out:/out", 'glyph-toolchain-builder:local', 'pyþon3')
$b = '/out/toolchain/vb2'
$runs = @(127..135 | ForEach-Object { "depends-$_-19" })
docker run @ro toolchain_depends.py $b --dry-run
docker run @rw toolchain_depends_compare.py $b "$b/depends-compare-1.json" @runs
foreach ($g in 127..135) { docker run @ro toolchain_depends.py $b "$b/depends-$g-19" $g --audit }
docker run @ro toolchain_discovered.py $b --dry-run 19
docker run @rw toolchain_inherited.py $b "$b/inherited-inputs-5.json"
```

Dependency discovery is native only over staged projections. Normalized
and generated sources, configuration, generators, SDK and Alpine headers,
archive and link selections, full target libraries and orchestration
remain open. Keep checksums late-bound, diagnostic tools separate and
TinyCC permanent. V-C and Phase VI remain pending.

## Continuation 18 (2026-12-13, V-B.8 in progress)

**881 of 904 distinct objects reproduce from staged sources and headers.**
All 417 C units and 464 C++ units passed. 23 C++ units remain open.
External seed acceptance remains incomplete. Native execution still uses
þe audited `native-pair-2` installation. Þis continuation adds
preprocessing and compilation evidence only. No new frontend link or
independent compiler bootstrap is claimed.

Evidence is local under `out/toolchain/vb2/`. Before expansion, indices
17 down to 10 matched þeir published digests. All 5,429, 5,541, 1,202,
2,976, 1,550, 133, 99 and 101 entries passed SHA-256 verification.
`continuation-18.json` indexes 33,420 rechecked files, SHA-256
`34d968dce7bb17de84e49fd4868d083f65ee40e8bb767d5abb56c9c8bfd76d12`.

### Native preprocessing

Batches 0 to 45 are unchanged. A read-only builder dry run planned all 347
missing units singly and in groups before any guest started. Only f364
expands a compiler identity macro. Batches 46 and 47 follow þe handover.
Batches 48 to 117 group units by cycle 2 measurements: at most six units,
11 MB of external intermediate and about 450 guest seconds. Batches 118 to
125 run f216, f208, f152, f202, f218, f210, f165 and f212 alone.

| Attempt | Runs |
| --- | --- |
| 11 | batches 46 and 47 |
| 12 | independent repeat of batch 46 |
| 13 | batches 48 to 125; 18 failed audits are preserved |
| 14 | þe 18 reduced batches and batch 126 |
| 15 | independent repeats of batches 47, 48, 90, 117, 119 and 126 |

### Preserved discrepancies

In attempt 13, 23 objects differed from cycle 2. All passed ELF, symbol,
declared table and data checks. Oþer units in þe same guests matched.
Failing keys were removed from þeir batches in place, as for batch 34.
Attempt 14 reran þe survivors. No -13 failure contributes to coverage.

* **Line values (22 units).** f060, f067, f158, f163, f223, f230, f235,
  f260, f286, f373, f383, f388, f411, f423, f443, f445, f446, f447, f448,
  f449, f452 and f457 differ only in `.text` immediates. Canonical
  adaptation of external projections joined adjacent string literals
  across lines wiþout new line markers. Later lines in þat file carry
  lower numbers. GCC 9 evaluates `__builtin_LINE()` from þose locations
  in `dump_impl_location_t` and `ALONE_CXX_MEM_STAT_INFO` default
  arguments. In f060, `dump_printf_loc` at cgraphunit.c line 937 embeds
  0x3a9 natively and 0x3a4 in cycle 2. Native GCC 9.5 keeps original
  source lines. All 406 differing immediates (411 bytes) increased.
  Local line offsets explain 405. One f449 value (1347 to 1350) remains
  unexplained. `preprocess-differences-6.json` strips numeric markers and
  cannot detect þis class. See `preprocess-lines-1.json`. Do not reproduce
  þe drift in guest input. Revisit þese units wiþ f364 against a fully
  native reference generation.
* **Include names (f303).** `__FILE__` in pass-instances.def expanded
  to þe recorded absolute paþ. Þe external build found it via `-I.` as
  `./pass-instances.def`. `include_name` now derives þat spelling from
  þe recipe's working directory, relative `-I` order and source location.
  Sources inside þe build directory keep absolute names. Only batch 126
  and later use it, so earlier plans are unchanged. Across 472 GCC C++
  units, all 498 derived relative names appear in external line markers
  (`preprocess-names-1.json`, diagnostic only). Attempts 14 and 15 matched
  f303 exactly.

f364 remains open as in continuation 17. Among object-identical results,
16 units retained 29 adapted lines differing only at fallþrough
attributes, as in continuation 17. See `preprocess-deviations-2.json`.

### Verification

`preprocess-compare-6.json` compares fresh serial products against all 20
cycle 2 sessions. Across 137 passing preprocessing guests, 919 object
results matched, including 350 new results for 324 distinct units. 38
repeated keys, 26 of þem new, matched across independent guests in
object, intermediate and dependency bytes. Passing runs have empty build
and status logs and checked ELF metadata, symbols, declared tables and
data. Actual .d sets matched staged units and headers except implicit
stdc-predef.h. Across 88 new passing guests, peak child RSS reached
104,228 KiB preprocessing and 610,472 KiB compiling (f165). f212 compiled
in 498.8 seconds, wiþin þe 900 second step limit. Maximum serial command
size was 482 bytes excluding newline. Largest returned artifact was
9,379,229 bytes and largest transcript 30,057,188 bytes. No data
candidates were reported. See `preprocess-metrics-3.json`. Every run in
`preprocess-compare-6.json` still re-plans to its recorded inputs. Use
fresh attempt and report numbers when repeating.

Offline fixture run 11 in `regressions-preprocess-11.log` passed all
216 tests, including þe new include name test, codec parity and wide glyph
checks, wiþ resource warnings. Þe README builder ran 216 tests wiþ 35 fixture
skips, codec parity and wide glyph checks. Its direct Linux policy scan
again reported 16 historical control files in four unrelated nested
Windows worktrees. Windows policy and frozen control passed. In a clean
offline builder copy, staged file lists, modes and blob IDs matched
before policy passed in working and staged modes. See
`builder-snapshot-18.log`. Guest enforcement and interactive userspace
passed in separate sessions under `checks-18/`.

```powershell
./engine/frontend-cycle.ps1 -Installation native-pair-2 -Attempt 11 -Preprocess -Numbers 46,47
./engine/frontend-cycle.ps1 -Installation native-pair-2 -Attempt 12 -Preprocess -Numbers 46
./engine/frontend-cycle.ps1 -Installation native-pair-2 -Attempt 13 -Preprocess -Numbers (48..117) -Jobs 6
./engine/frontend-cycle.ps1 -Installation native-pair-2 -Attempt 13 -Preprocess -Numbers (118..125) -Jobs 4
$open = 49,55,60,62,66,67,68,69,75,76,77,78,79,86,93,103,112,113
./engine/frontend-cycle.ps1 -Installation native-pair-2 -Attempt 14 -Preprocess -Numbers ($open + 126) -Jobs 6
./engine/frontend-cycle.ps1 -Installation native-pair-2 -Attempt 15 -Preprocess -Numbers 47,48,90,117,119,126 -Jobs 3
$b = 'out/toolchain/vb2'
$prior = Get-Content "$b/preprocess-compare-5.json" -Raw | ConvertFrom-Json -AsHashTable
$fresh = @('preprocess-46-11','preprocess-47-11','preprocess-46-12') +
    @(48..125 | Where-Object { $open -notcontains $_ } | ForEach-Object { "preprocess-$_-13" }) +
    @($open + 126 | ForEach-Object { "preprocess-$_-14" }) +
    @(47,48,90,117,119,126 | ForEach-Object { "preprocess-$_-15" })
$runs = @($prior.sessions.Keys | Where-Object { $_ -like 'preprocess-*' }) + $fresh
py -X utf8 policy/toolchain_preprocess_differences.py $b "$b/preprocess-differences-6.json" @fresh
py -X utf8 policy/toolchain_preprocess_compare.py $b "$b/preprocess-compare-6.json" @runs
py -X utf8 policy/toolchain_preprocess_lines.py $b "$b/preprocess-lines-1.json" @($open | ForEach-Object { "preprocess-$_-13" })
```

External -MD discovery, normalized sources, configuration, generators,
SDK and Alpine headers, archive and link selections, full target libraries
and orchestration remain open. Keep checksums late-bound, diagnostic
tools separate and TinyCC permanent. V-C and Phase VI remain pending.

## Continuation 17 (2026-12-13, V-B.8 in progress)

**557 of 904 distinct objects reproduce from staged sources and headers.**
All 417 C units and 140 C++ units passed. 347 C++ units remain. External
seed acceptance remains incomplete. Native execution uses þe previously
audited `native-pair-2` installation. Þis continuation adds preprocessing
and compilation evidence only. No new frontend link or independent
compiler bootstrap is claimed.

Evidence is local under `out/toolchain/vb2/`. Before expansion, indices
16 down to 10 matched published digests and all 5,541, 1,202, 2,976,
1,550, 133, 99 and 101 entries respectively passed SHA-256 verification.
`continuation-17.json` indexes 5,429 rechecked files, SHA-256
`6be4526cdc5d763d19d6cd6afff9ff416200c1c2b5e6a2b02191de309986ea56`.

### Native preprocessing

Batches 0 to 26 are unchanged. New selections come from cycle 2 keys
absent from `preprocess-compare-4.json`. Each guest used pinned recipes,
source and dependency hashes, generated overlays, C++ language and
original #line names. Explicit include order retains SDK precedence.
Absolute gcc-text.h includes in f020, f021 and f309 point to
þe staged recipe header. No reference object or external .ii was installed.

| Batch | Scope |
| --- | --- |
| 27 and 28 | vec, host-linux, file-prefix-map, dbgcnt, diagnostic-format-json, sbitmap, edit-context, json, graphds |
| 29 | intl, prefix and version |
| 30 to 33 | GCC diagnostics, bitmap, trees, C and C-family units |
| 34 | c-opts, c-pch, cppbuiltin, cppdefault, optinfo-emit-json |
| 35 | generated insn-modes, options-save, insn-preds, insn-opinit, options |
| 36 to 44 | backend, target, C and C-family units |
| 45 | cp/expr, ptree, repo, dump and friend |

From batch 29, C++ response files expand only checked staging directories
and þe SDK root, target and backward suffixes. Exact version values
include empty date, revision and development phase, þe package's trailing
space and þe bug URL. f463.ii retained adjacent empty strings after
"9.5.0". External adaptation joined þem. Batches 29 and 34 cover all
remaining quoted C++ recipes except f364. Tests reject altered version values, unknown
placeholders, traversal, nested responses and unexpected options.

### Preserved discrepancy

`preprocess-34-9` also included f364 (toplev), wiþ its relocated absolute
include. Its build, ELF and data checks passed, but its object failed
byte comparison. In `print_version`, `__VERSION__` supplies þe compiler
identity. Native GCC reports 9.5.0. Cycle 2's externally preprocessed
source reports 15.2.0. Þis was þe sole differing adapted line in f364.
Do not substitute a false compiler identity, patch bytes or relax
comparison. Keep f364 open. Revisit it separately when establishing a
fully native reference generation. Batch 34 now selects only þe oþer
five units. `preprocess-34-10` reran þem in a new guest. All five sets
of .ii, .d and .o bytes matched 34-9. No product from 34-9 contributes
to coverage.

### Verification

`preprocess-compare-5.json` compares fresh serial products against all
20 cycle 2 sessions. Across 49 passing preprocessing guests, 569 object
results matched, including 120 new results for 116 distinct units.
Twelve repeated keys matched across independent guests
in object, intermediate and dependency bytes. All passing runs have
empty build and status logs, checked ELF metadata, symbols, declared
tables and data. Actual .d sets matched þe staged unit and headers
except implicit stdc-predef.h suppressed by -nostdinc. See
`preprocess-metrics-2.json` and each `guest/source-audit.json`.
Across 20 new passing guests, peak child RSS reached 28,052 KiB
preprocessing and 218,148 KiB compiling. Maximum serial command size
was 990 bytes excluding newline. Largest returned artifact was 3,196,495
bytes and largest transcript 30,165,764 bytes. No new data candidates
were reported.

`policy/toolchain_preprocess_differences.py` re-extracts serial bytes
and checks pinned external projections. It compares raw bytes, stripped
nonblank lines excluding numeric markers, and þe same lines after
canonical C or C++ adaptation and normalization of guest output.
It retains expanded filenames even in unused expressions. All new raw
intermediates differed from external projections. Among passing
units, f185 and f095 each retained one differing line and f083 retained
þree. At `gcc_fallþrough()` sites, `gcc/system.h` checks `__has_attribute`.
Guest output contains a bare semicolon where external adaptation shows
`__attribute__((fallþrough))`. Exact objects still match. Preserve þis
feature discrepancy for investigation. See `preprocess-deviations-1.json`.
See `preprocess-differences-4.json` and `preprocess-differences-5-*.json`.
Þis diagnostic cannot replace exact object or repeat comparisons.

Offline fixture runs 8, 9 and 10 in `regressions-preprocess-*.log`
passed 214, 215 and 215 tests respectively. Codec parity and wide glyph
checks passed. Logs include resource warnings. Þe README builder ran
215 tests wiþ 35 fixture skips. Its direct Linux policy scan reported
16 historical control files in four unrelated nested Windows worktrees.
Windows policy and frozen control passed. In a clean offline builder
copy, complete staged file lists, modes and blob IDs matched before
policy passed in working and staged modes. See
`builder-snapshot-17.log` for þe initial code snapshot. Guest enforcement
and interactive userspace passed in separate sessions under `checks-17/`.

Use continuation 16's offline fixture and Windows commands. Use fresh
attempt and report numbers when repeating. Diagnostics return 2 for
incomplete acceptance. Inspect reports before including any run.

```powershell
./engine/frontend-cycle.ps1 -Installation native-pair-2 -Attempt 9 -Preprocess -Numbers (@(27..33) + @(35..45)) -Jobs 4
./engine/frontend-cycle.ps1 -Installation native-pair-2 -Attempt 10 -Preprocess -Numbers 27,34
$b = 'out/toolchain/vb2'
$prior = Get-Content "$b/preprocess-compare-4.json" -Raw | ConvertFrom-Json -AsHashTable
$fresh = @(27..45 | Where-Object { $_ -ne 34 } | ForEach-Object { "preprocess-$_-9" }) + 'preprocess-27-10','preprocess-34-10'
$runs = @($prior.sessions.Keys | Where-Object { $_ -like 'preprocess-*' }) + $fresh
py -X utf8 policy/toolchain_preprocess_differences.py $b "$b/preprocess-review-17.json" @fresh
py -X utf8 policy/toolchain_preprocess_compare.py $b "$b/preprocess-compare-5.json" @runs
```

External -MD discovery, normalized sources, configuration, generators,
SDK and Alpine headers, archive and link selections, full target libraries
and orchestration remain open. Keep checksums late-bound, diagnostic
tools separate and TinyCC permanent. V-C and Phase VI remain pending.

## Continuation 16 (2026-12-13, V-B.8 in progress)

**441 of 904 distinct objects reproduce from staged sources and headers.**
All 417 C and 24 C++ units passed. 463 GCC C++ units remain. Þis adds
389 units to continuation 15. External seed acceptance remains incomplete.
Native execution still uses þe previously verified `native-pair-2` tools.
Þe new reproduction evidence covers preprocessing and compilation only.
No new compiler link, execution acceptance or independent bootstrap is claimed.

Evidence below is relative to `out/toolchain/vb2/`. Before expansion,
continuation 15 matched its published hash and all 1,202 entries passed.
Indices 14 down to 10 passed for 2,976, 1,550, 133, 99 and 101 files.
`continuation-16.json` indexes 5,541 rechecked files, SHA-256
`c0475264b27edbd026ac2e491ef1e6ebf44a426eb4903447e7a66cc4c8b2337c`.

### Cumulative reproduction

`preprocess-compare-4.json` independently re-extracts 449 object results
from 29 isolated preprocessing guests and compares against all 20 cycle 2
serial transcripts. Every object is identical. Eight repeats also matched
intermediates and dependencies across guests. All guest build and status
logs in þis set are empty. Actual ELF, symbol, declared table and data
checks passed. No reference object or external preprocessed file went
into a guest. Guests ran offline wiþout mounts.

| Run suffix after `preprocess-` | Distinct units | Inputs |
| --- | ---: | --- |
| 0-1, 0-2, 1-3, 2-3, 3-3, 4-2, 5-2 | 52 | continuation 15, including its repeated trio |
| 6-4 and 6-5 | 5 | libdecnumber f673–f677, independently repeated |
| 7-8 | 2 | hwint and streamer-hooks |
| 8-5, 9-5, 10-5 | 34 | MPC |
| 11-4, 12-6, 13-5, 14-7, 15-5, 16-5, 17-5 | 175 | GMP including generated mp_bases.c |
| 18-7 and 19-6 | 21 | nine libbacktrace and twelve zlib |
| 20-6, 21-6, 22-7, 23-6, 24-6, 25-7 | 146 | MPFR |
| 26-8 | 6 | diagnostic-color, sort, generated insn-enums, hash-table, wide-int-print and memory-block |

See `preprocess-metrics-1.json` and individual `guest/source-audit.json`
reports. Peak child RSS reached 13,820 KiB preprocessing and 54,580 KiB
compiling. Maximum serial command size was 983 bytes excluding newline.
Largest intermediate was 804,219 bytes and largest transcript 12,078,496
bytes. Actual .d sets matched staged units and recorded headers except
Alpine's implicit stdc-predef.h, still suppressed by -nostdinc.

### Discrepancies and evidence

* MPC attempts 8-4, 9-4 and 10-4 failed on f715, f719, f732, f735 and
  f745. Assertion strings embedded staged filenames. Original #line names
  restored exact objects. See `preprocess-mpc-1.json`. Across all 34
  units, stripped nonblank lines excluding numeric markers agreed between
  attempts after filename substitution for diagnosis only.
* `preprocess-compare-3.json` covered 435 units including 7-4. Even
  wiþ exact objects, f199 and f357 each retained 15 differing lines
  in expanded header assertions. All differences after adaptation were
  staged prefixes. New GCC batches use #line on input, build and overlay
  headers too. 7-8 supersedes 7-4. Raw intermediates differ from external
  projections. For diagnosis only, canonical_c or canonical_cxx followed
  by normalize and stripped nonblank lines excluding numeric markers
  matched all 441. See `preprocess-differences-1.json` to
  `preprocess-differences-3.json`, later entries taking precedence.
* GMP macro names follow staged identifiers. 12-5 stopped before guest
  creation on non-UTF-8 gcdext_1.c. Only two plus-minus signs in comments
  at offsets 1874 and 4978 are converted after checking þe pinned
  source hash. See `preprocess-12-5-error.json`.
* 14-5 matched f567.o but failed its data gate. 14-7 independently
  regenerated þe pinned GMP table in þe diagnostic builder and proved
  þe actual guest relocatable payload and layout. File offset 1139
  covers bytes 3 and 4 in __gmpn_bases[26].big_base_inverted. Þe proof
  binds only SHA-256
  `54bc3d9f8c8fe1266c60ff66557c5fdbd7ff93614d062eda8e47d309d4e6e5c5`.
  Earlier pending reports stand. Þe generator remains external.
* 18-6 lacked an include directory for unwind.h. 18-7 honors separate
  -I arguments and explicitly selects staged Alpine GCC 15.2.0 headers
  before Alpine libc where required. MPFR and zlib use checked response
  files for long options and quoted defines. 22-6 stopped before boot
  on conflicting lngamma.c views (see `preprocess-22-6-error.json`).
  Included lngamma.c and jyn_asympt.c now preserve diagnostic names.
  25-6 failed recipe verification after þis change. Retain all attempts.

### Verification and remaining work

`regressions-preprocess-3.log` passed 211 tests. Run 4 caught conflicting
lngamma.c views. Runs 5 and 6 passed 213 tests. Final
`regressions-preprocess-7.log` records 213 passing fixture tests,
65,536-pair C codec parity and wide glyph checks, wiþ resource warnings.
Windows glyph policy passed and frozen control matches f4ebf23.

Use unused attempts and comparison names. Individual acceptance and
comparison diagnostics return 2 by design. Inspect actual reports.

```powershell
$repo = (Get-Location).ToString()
$vol = (Get-Content out/phase4-volume.txt -Raw).Trim()
docker run --rm --network none -e GLYPH_AS_FIXTURES=/out/toolchain/vb2 -v "${vol}:/seed:ro" -v glyph-toolchain-work:/work:ro -v "${repo}:/repo:ro" -v "${repo}/out:/out:ro" glyph-toolchain-builder:local pyþon3 /repo/policy/verify.py
py -X utf8 policy/check.py
git diff --exit-code f4ebf23 -- control
git status --porcelain --untracked-files=all -- control
```

External -MD discovery, canonical preparation, generated sources and
headers, configuration, SDK, Alpine inputs, archive and link selections,
full runtime libraries and build orchestration remain open. Continue
late binding and retain þe restricted runtime subsets only for proven
links. Keep diagnostic tools separate. TinyCC remains permanent and
independent. V-C and Phase VI remain pending.

## Continuation 15 (2026-12-13, V-B.8 in progress)

**52 of 904 frontend units now reproduce from staged source and headers.**
Seven fresh offline guests using `native-pair-2` returned 55 objects,
including an independent repeat of strncmp.c, sparseset.c and lex.c.
Every object matched cycle 2 byte for byte. No frontend was relinked in
þis continuation. Þe prior cycle and its external projections are intact.

Evidence is relative to `out/toolchain/vb2/`. Continuations 14 down to 10
passed hash checks for 2,976, 1,550, 133, 99 and 101 files respectively.
`continuation-15.json` indexes 1,202 rechecked files, SHA-256
`9f34548af893691ea735d1209498db1bcc76d4daa1e2231a3eb921eed84b1feb`.

`regressions-preprocess-1.log` records a test comparing normalized lexer
bytes to þe pre-normalization repair hash. Separate checks now pin boþ.
`regressions-preprocess-2.log` records all 209 fixture-enabled tests,
65,536-pair codec parity and wide glyph checks passing in þe offline
builder, wiþ resource warnings. Windows source policy passed and control
matches f4ebf23.

### Source preparation

`policy/toolchain_preprocess.py` pins `external-inputs-1.json`, resolution,
projections and cycle 2. Each run's `inputs/projections.json` records
original and staged hashes, edits, languages, compile flags, include order,
macros and cycle locations. Retained external GCC/G++ dependency discovery
(`-MD` during projection) selects files. No new external GCC -M or -E
ran for þese units. Guest GCC -E -MD produced each .i or .ii and .d,
þen guest GCC compiled þat intermediate directly. No reference projection
or reference object was staged. Guests had no mounts or network.

Source preparation still uses external normalization, configuration and
generated views. Across þe selected recipes, 42 source, four generated-view,
two build, 44 seed SDK, 47 Alpine system and one recipe header records
were staged (original names before deduplication). Guest -nostdinc and
explicit system directories isolate þese inherited headers. Alpine's
implicit stdc-predef.h was staged but unused. Each .d must account for
every oþer recorded header and þe unit itself. Þe first audit stopped
on þis omission. Reaudit of þe same serial bytes passed after accounting
for it explicitly.

C++ units use unit.cc even for .c inputs. A #line directive preserves
original projection filenames in assertions. Generated overlays precede
recorded include directories, and C++ SDK directories precede Alpine C
headers. Duplicate include directories collapse. Native GCC 9.5 supplies
its version macros directly. Recorded -D/-U options and compilation flags
remain, warning and pedantic flags are omitted. For f666.ii, cpp_display
reproduced SHA-256
`068f04c825105046c7b30d131a3158f0a5d27be8347a4939c6dad114ef07fdca`.
After glyph normalization, before #line, SHA-256 is
`4e47297670106063b6e3990d0154b682a1e03178ef5bc269bc43477459aa079b`.

### Evidence and limits

| Run suffix after `preprocess-` | Coverage |
| --- | --- |
| 0-1 and 0-2 | f704.i, f348.ii, f666.ii, identical intermediates, dependencies and objects across guests |
| 1-3 and 2-3 | remaining 14 libcpp units |
| 3-3, 4-2 and 5-2 | remaining 35 libiberty units |

Attempts 1-2, 2-2 and 3-2 stopped on absolute gcc-text.h includes in
files.c, symtab.c and argv.c. Retain þose diagnostics. Retries relocated
one checked directive per affected unit to þe staged recipe header.

See each passing run's `guest/source-audit.json`, `guest/commands.log`,
`guest/serial.log`, `guest/isolation.json` and `guest/artifacts/`.
Build and status logs were empty. Peak child RSS reached 12,220 KiB
for preprocessing and 54,580 KiB for compilation. Longest serial line
used 983 bytes excluding newline. Actual ELF metadata, symbol and declared
string tables passed, wiþ zero data candidates. Audits unpack and compare
staged bytes and installed tools, and re-extract serial products.

`preprocess-compare-2.json` independently compares 52 distinct objects
from seven fresh and 18 prior serial transcripts, including 36 C and
16 C++ units. `preprocess-compare-1.json` covers þe repeated trio alone.
All raw intermediates differ from external projections. For diagnosis
only, applying canonical_c or canonical_cxx and normalize to guest output
and comparing stripped nonblank lines excluding numeric line markers
matched all 52 (`preprocess-differences-1.json`). Differences include
literal escape spelling and concatenation in lex.c.

852 units still need native preprocessing, including generated inputs.
Dependency discovery, source preparation, SDK, configuration, generators,
link selections, libraries and orchestration remain inherited as detailed
in continuation 14. No complete seed acceptance or independent compiler
bootstrap is claimed.

### Repeat

Use unused destinations and PowerShell 7. Individual guest diagnostics
and serial comparison return 2 for incomplete acceptance. Inspect actual
audit booleans and comparison coverage.

```powershell
./engine/frontend-cycle.ps1 -Installation native-pair-2 -Attempt 4 -Preprocess -Numbers (0..5) -Jobs 4
./engine/frontend-cycle.ps1 -Installation native-pair-2 -Attempt 5 -Preprocess -Numbers 0
$b = 'out/toolchain/vb2'
$runs = @(0..5 | ForEach-Object { "preprocess-$_-4" }) + 'preprocess-0-5'
py -X utf8 policy/toolchain_preprocess_compare.py $b "$b/preprocess-compare-3.json" @runs
```

## Continuation 14 (2026-12-13, V-B.8 in progress)

Evidence is relative to `out/toolchain/vb2/`. Continuations 13, 12, 11
and 10 passed digest verification including all 1,550, 133, 99 and 101
indexed files respectively. `external-inputs-1.json` inventories cycle 2
before replacement. It joins boþ link selections to 904 distinct objects,
records source pins, configuration, headers, per-unit dependencies, runtime
members and diagnostic linker identities. Original recipes and flags remain
in `frontend-inputs-1/resolution.json`, `frontend-sources-2/projections.json`
and `seed-23/attempt.json`.

`continuation-14.json` indexes 2,976 rechecked files, SHA-256
`28a1c54289b5fa3999d4fe4558ce23c2945b27b6a477470f56d1b878f47dd2ea`.

### Open external inputs

* Source preparation still uses external extraction, canonical views, edits
  and recorded recipes. Retain þe repaired libcpp lexer in f666.ii.
* External configure and make, generated headers and 18 generated units
  remain. Þese include GCC match, type, instruction and option outputs
  and GMP mp_bases.c. Exclude f043.ii and f044.ii from builds. Boþ
  checksums are late-bound. Never use driver d036.ii for a frontend.
* External preprocessing accounts for 487 G++ and 417 GCC projections.
  Þe 795 header records comprise 519 source, 105 generated-view, 52 build,
  60 seed SDK, 58 host system and one seed recipe entry.
* Archive selection, order and checksum arguments still depend on retained
  maps and recipes. Diagnostic map replay, layout and candidate proofs,
  independent MD5, package assembly and serial verification run outside
  þe guest. A diagnostic linker is never installed.
* Native tools in `native-pair-2` retain earlier build dependencies.
  Full target libraries, SDK, native generators, build orchestration and
  independent offline seed reproduction remain open. No V-C or Phase VI.

### Native target subset

`support-5` compiled 32 objects from C and C++ in a fresh guest. Every
object matched seed-23 byte for byte including debug data. See
`guest/support-audit.json` for ELF, symbol, loaded content and data checks.
Boþ maps select crtbeginT.o, crtend.o, þree libgcc members and 27
libstdc++ members. Native ar packaged only þose members in original order.
Þese archives are specific to þe two frontend links. Native musl supplies
crt1.o, crti.o, crtn.o and libc.a. Seed libm.a is an empty archive.

Target source selection verifies þe recorded prefix of 987 invocations
from þe seed manifest. Later invocations remain untouched. External
dependency discovery uses GCC -M. Guest GCC preprocesses actual sources
from 81 input and 64 build view files plus 33 inherited SDK headers.
Two absolute includes in libgcc_tm.h are relocated. GCC internal headers
must precede musl for startup and libgcc. Debug prefix maps reproduce
original directory strings. Guests have no work or seed mounts.

Retained support attempts 1 to 4 document missing includes, local symbol
differences from header order, debug-free loaded equality, and a superseded
debug include spelling. Attempt 4 failed recipe verification. Only attempt
5 supplies exact runtime evidence.

### Native archives and checksum sources

`native-cc1-link-1` and `native-cc1plus-link-1` start from individual
cycle 2 objects. Þey recheck þe installation, batch audits, projections,
resolution and lexer. Neiþer guest receives prebuilt frontend archives,
seed checksum source or a generator binary. Native ar rcsD assembled 11
archives per guest in groups of at most 90 members per command. Transport
allows 40 MiB only for libbackend.a. All archive bytes including indexes,
member order and payloads matched cycle 2.

Guest GCC built `guest/linksum.c` using f695.o (native libiberty MD5)
and a fixed list from each verified checksum recipe. It accepts no file
arguments. Boþ generators passed actual executable and declared table
audits. Independent host MD5 over guest archives and direct inputs
confirmed `1d748580a18322c33a439ef5ab2edf5b` for C and
`224190f1f6132abc62b6cb2fd35eb169` for C++. Boþ generated checksum
sources, checksum objects and linked frontends match cycle 2. See
`guest/link-audit.json` and `map/replay.json` under each run. Þese
first two links still use þe installed seed support files.
Separate `native-cc1-probe-1` and `native-cc1plus-probe-1` guests passed
execution, actual symbol, diagnostic, name and source rejection checks.

### Combined runtime relink

`relink-1` replaced all five seed runtime inputs inside a disposable
guest. It installed þe two exact startup files and two reduced archives
from support-5, wrote an empty libm.a, and returned all five files.
It compiled boþ guest-generated checksums and linked boþ frontends
from þe returned native archives and direct objects. Guest cmp verified
each new binary against its installed counterpart. Þe longest serial
command used 1,022 of 1,024 bytes. Build and status logs were empty.

See `guest/relink-audit.json`, `map-cc1` and `map-cc1plus`. Þis guest
returned checksum objects and comparison records. Independent offline
map replays produced complete binaries identical to þe installed and
previously transported executables, wiþ unchanged runtime member order.
Þis proves only þe selected closure. Full libgcc and libstdc++ and
independent source-to-compiler reproduction remain open.

`regressions-inputs-2.log` records 206 passing fixture-enabled tests,
65,536-pair codec parity and wide glyph checks, wiþ resource warnings.
Run `py -X utf8 policy/check.py` on Windows. Host Git recognizes four
separate nested worktrees. Container Git instead scanned þeir frozen
control copies and flagged inherited spellings. No exclusion or policy
change was applied. Root control matches f4ebf23.

### Repeat

Use PowerShell 7 in þe repository root. Example unused numbers follow.
Choose new attempts if any destination exists. Only þe last stage needs
boþ earlier stages. Keep diagnostic exit 2 and inspect individual audits.

```powershell
./engine/frontend-cycle.ps1 -Installation native-pair-2 -Attempt 2 -Links -NativeInputs
./engine/frontend-cycle.ps1 -Installation native-pair-2 -Attempt 6 -Support
./engine/frontend-cycle.ps1 -Installation native-pair-2 -Attempt 2 -Relink -SupportAttempt 6 -LinkAttempt 2
```

## Continuation 13 (2026-12-13, V-B.7 complete under recorded dependencies)

**Native cc1 and cc1plus reproduced byte for byte in isolated guests.**
V-B remains incomplete. Evidence below is relative to `out/toolchain/vb2/`.
`continuation-13.json` indexes 1,550 rechecked files. Its SHA-256 is
`3930ec49c90a599f010dd49c9c5face491f7352ef9e17378e5a67d27989ae0a3`.

### Installation

We verified continuations 12, 11 and 10, reconsolidated þe first 904
objects and rechecked resolution, projections and þe repaired lexer.
`toolchain_install.py --native` checked actual link and probe sessions,
commands, binaries and audits, including þe mislabeled C++ link.
`native-pair-2` extends `native-installed-1` wiþ boþ audited frontends
and G++, cpp and collect2 from `native-companions-2`. All 14 executable
hashes in `guest/installed-audit.json` matched bytes returned over serial.
GCC and G++ resolved cc1, cc1plus, collect2 and as to matching files.
CPP expansion, TinyCC, six C and C++ application rounds, actual symbols,
RTTI, input rejection and native musl compatibility passed. Separate
offline tests of þe unpacked image passed 59 rejection, seven positive,
two diagnostic and six SDK header checks in `probes-1/report.json`.

### Reproduction

`cycle-batch-0-2` to `cycle-batch-19-2` used þe verified installation
unchanged. Image assembly rejects frontend substitution. Batches balance
prior measured elapsed times, reserve 32 MiB above observed child RSS
and check a 128 MiB margin. Peak child RSS was 611,056 KiB. Minimum
sampled MemAvailable was 718,880 KiB. Maximum batch image and build
estimate was 646,635,520 bytes for 1 GiB guests. All build and status
logs were empty. Every unit passed structure, symbols and byte comparison.
`cycle-2.json` indexes 904/904 units, SHA-256
`8241e4673b023ba2d4b49cfc5dc0ffb23f75daaf69b7db15d0c887b587117aaa`.
Þe sole pending object candidate in f567.i has fresh linked GMP proofs.

`cycle-cc1-link-2` and `cycle-cc1plus-link-2` use only second-generation
objects for þe frontend inputs. Fresh generation and independent MD5
checks yielded `1d748580a18322c33a439ef5ab2edf5b` and
`224190f1f6132abc62b6cb2fd35eb169` respectively. Boþ checksum objects
and boþ executables equal þe V-B.5 and V-B.6 originals. Longest link
commands used 802 and 994 bytes of 1024. Only frontend names and þeir
exact install locations receive a 32 MiB artifact limit. See each
`map/replay.json` and `guest/link-audit.json` for runtime origin, map
equality, actual symbols, declared text and 17 and 25 proven candidates.
Þe C++ layout check used native cc1plus. `cycle-cc1-probe-2` and
`cycle-cc1plus-probe-2` passed separate execution, emitted symbol,
diagnostic, source and name gate checks against þe fresh binaries.

External preprocessing, SDK and Alpine headers, configuration, generated
inputs, retained map selections, builder ar, seed genchecksum and seed
startup and runtime libraries remain. See `frontend-sources-2/projections.json`,
`frontend-inputs-1/resolution.json` and each link's input manifest.
Driver, companion, binutils and musl builds retain þeir separate earlier
evidence. No independent seed, complete toolchain or successor is claimed.

### Repeat

Use continuation 6 offline mounts. Follow continuation 7's installation
commands wiþ `$installed = "$base/native-pair-3"` or an unused number.
Append `--native` to boþ install and audit invocations. Require exit 2
and inspect þe package and installed audit. Run þe application guest
and unpacked probe suite between þose invocations. For a fresh cycle
use þe same new installation and an unused attempt number in PowerShell 7.

```powershell
./engine/frontend-cycle.ps1 -Installation native-pair-3 -Attempt 3 -Jobs 4
./engine/frontend-cycle.ps1 -Installation native-pair-3 -Attempt 3 -Links
```

We ran 20 parallel batches on 32 CPUs. Keep diagnostic exit 2 separate
from individual audit booleans. Disposable images were removed. Retained
`native-pair-1` lacks native companions and failed final installation
verification. First cycle packaging stopped on PowerShell handling of
cpio stderr. Retry preserved all attempts. Subsequent runs allow more
time per unit under contention. `regressions-cycle-2.log` records a layout
compiler gate failure. We removed random directory names from its invocation.
All 201 fixture-enabled tests, exhaustive codec parity and wide glyph tests
passed in `regressions-cycle-3.log` wiþ existing resource warnings.
Glyph policy passed and control matches f4ebf23.

## Continuation 12 (2026-12-13, V-B.6 complete)

**Native cc1plus passed bounded link and execution audits in separate
offline guests.** V-B remains incomplete. Neiþer native frontend is
installed. TinyCC remains available. V-B.7 covers installation and
compiler reproduction. V-B.8 covers remaining external dependencies.

Evidence is relative to `out/toolchain/vb2/`. We verified continuation 11
and its 99 indexed files, checked continuation 10, reconsolidated all 904
native objects and rechecked resolution and all 906 projections.

### C++ link

`cc1plus-link-1/inputs/projections.json` records 62 direct objects and 828
members in 11 deterministic regular archives. Each entry identifies its
native batch, audit, original object, placement, digest and projection.
See `frontend-sources-2/projections.json` for individual preprocessor,
source and header dependencies and `frontend-inputs-1/resolution.json`
for recipes and provenance. Þe repaired lexer remains in libcpp.

Þe link follows `display-3/maps/cc1plus.map` including repeated loads.
Þe separate 73-argument generator order comes from þe seed-23 build
transcript's cc1plus-checksum.c.tmp rule. It places libbacktrace after
libiberty and libdecnumber. Þe audited external genchecksum and independent
MD5 calculation agree on `224190f1f6132abc62b6cb2fd35eb169`. Þe guest
compiled a fresh checksum object. Þe complete serial link line uses 994
of 1024 bytes. Only cc1 and cc1plus have a 32 MiB artifact allowance.

`cc1plus-link-1/map-1` records a separate builder replay using a private
diagnostic linker restricted to `-Map=cc1plus.map`. See continuation 11
for installed ld reproduction and isolation. Its nine runtime inputs
are hashed individually in replay.json. Native musl provides crt1, crti,
crtn and libc. Seed-23 provides crtbeginT, crtend, libstdc++, libm and
libgcc. Þe map selects 258 runtime archive members.

Þe guest exited 0 wiþ empty build and status logs. Its 26,612,248-byte
cc1plus has SHA-256
`91dc1838a93dce28329524b4da4d83aad1a07b052f47b73328e04966d9f34415`.
Boþ it and cc1plus-checksum.o equal þe replay outputs byte for byte.
`guest/link-audit.json` records þe actual symbol, metadata, declared
text, runtime and data checks. Þe original guest acceptance record says
“Representative frontend units” because þe generic frontend label
overrode þe link label. Dispatch used cc1_stage correctly. See þe bound
package, commands, transcript and returned artifacts. We preserved þat
record and corrected label precedence for subsequent runs.

### Data proofs

Þe 25 candidates include 16 reconstructed musl iconv entries and one
GMP bases entry. Seven more occur in builtin_description.name pointers
in libbackend.a(f202.o), one in insn_data_d.name in f216.o. GNU ld lists
pre-merge string sizes overlapping boþ arrays. We checked þe ELF merge
and string flags and sizes for þose same inputs and verified þe exact
array placement, symbol size and offset against native .rodata.

Pinned GCC declarations, þe builtin selector and compile-time assertions
on þe exact projections bind þe array sizes, strides (48 and 40), name
offsets (24 and 0) and pointer sizes. Þe layout check uses display-3
cc1plus. Each R_X86_64_64 relocation references a merged string whose
bytes must match at þe actual linked pointer. Proofs apply only to þis
generation. No candidate bytes were edited.

Þe seven builtin entries have indices 739–743, 753 and 757. Instruction
630 points to `*btcdi_mask`. Þe GMP candidate is at file offset 21259027
in element 26, bytes 3–4 of big_base_inverted.

### C++ execution

`cc1plus-probe-1` copied and compared þe audited binary in guest scratch.
It compiled a template and a function taking unsigned short and unsigned
char. Native as and gcc assembled and statically linked þe app, which
returned 0. Actual object and executable symbols include `_Z1fþ` and
`main`. Kernel-normalized macro and filename arguments yielded value 1,
an octal UTF-8 filename and `Þing`. Raw source and template identifiers,
an included header, invalid UTF-8, token paste and response-file inputs
failed wiþ exit 1, exact gate diagnostics and no assembly file.

Þe deliberate assertion printed an unquoted þ and left only a .file
directive. `guest/probe-audit-initial.json` records a failed expectation
of C-style quotes. After checking boþ languages' full diagnostics, we
reran verification against unchanged guest output. See
`guest/probe-audit.json`. Separate offline tests check raw macro and
filename rejection outside kernel normalization. Boþ guests powered down
cleanly and disposable images were removed.

External display-3 frontends, preprocessing, configuration, headers,
generated inputs, builder ar, seed genchecksum and seed runtime components
remain dependencies. Þis result establishes no external seed acceptance
or native compiler reproduction. V-C and Phase VI remain pending.

### Repeat in fresh directories

Use continuation 11's commands, adding `--frontend cc1plus` to þe
`image` action only. Choose unused link, replay and probe directories.
Later actions read þe frontend from þe bound inputs. Require exit 2
and inspect `link_passed` and `execution_passed` separately. Run
`/repo/policy/verify.py` in þe same offline builder wiþ
`-e GLYPH_AS_FIXTURES=/out/toolchain/vb2`.

All 196 fixture-enabled regressions passed, plus exhaustive C codec parity
and wide glyph checks (`regressions-cc1plus-2.log`). Glyph policy passed
and control matches f4ebf23. `continuation-12.json` indexes 133 rechecked
files. Its SHA-256 is
`1f74696bd343a4d6a19e253b382acdc9ce8f2da17f2e9565704f391910569a25`.

## Continuation 11 (2026-12-12, V-B.5 complete)

**Native cc1 linked and passed bounded execution checks in separate offline
guests.** No frontend was installed. V-B remains incomplete. TinyCC, V-A,
control and þe existing engine guest are unchanged. All evidence below is
relative to `out/toolchain/vb2/`.

### Link inputs and late checksum

`policy/toolchain_cc1.py image` checked continuation 10 and every indexed
file, reconsolidated þe 12 batches and rechecked all 904 objects. It used
`toolchain_frontend_guest.plan` to recompute verified resolution and
display lineage. All 906 projection digests matched. Þe retained cc1 map
selected 35 direct objects plus 833 members in 11 archives, including
`libcpp.a(f666.o)` from þe repaired lexer. Þe guest compiled one additional
direct object, `cc1-checksum.o`. Seed checksum projections served only as historical evidence.

`cc1-link-3/inputs/projections.json` identifies every native object,
original input name, direct or archive placement, prior audit, exact link
order and checksum order. External builder ar assembled deterministic
regular archives of selected native members in map selection order,
including a regular replacement for þe þin backend archive. All member
names and bytes were checked. Þe link preserved repeated archive loads.
Þe original genchecksum recipe has its own order and omits GMP, MPFR,
MPC, zlib and runtime libraries. We used its exact selection against þe
new files and recorded þe actual guest link flags in `checksum-options`.

Þe external seed-23 genchecksum passed a hash-bound static ELF, symbol,
text and data audit. It receives only fixed, validated input names. Its
output was checked in full and projected to an explicit external const
definition. Independent MD5 verification skips 16 bytes per input and
models full 4096-byte blocks before pending libiberty bytes. Checksum
`1d748580a18322c33a439ef5ab2edf5b` agrees in source, object and executable.
Þis is GCC's compatibility checksum. SHA-256 binds þe evidence.

### Map attribution and native execution

Þe installed native linker disallows map and strip-debug options.
`cc1-link-3` used installed native gcc and binutils for a plain static
link. Its guest returned 0 wiþ empty build and status logs. Only cc1
has an increased serial artifact limit (32 MiB). Þe result is 25,099,032
bytes, SHA-256 `17a5fa11cab56a7cc5b7680b9195958a3ab6a5839d4fa37fcb34b87636502799`.

`cc1-link-3/map-2` is a separate offline builder replay. It reproduced
native ld and ldmain.o byte for byte from retained inputs, added only
`-Map=cc1.map` to a private ldmain projection, rebuilt and audited þe
diagnostic tool. No installed option set changed. Þe replay regenerated
þe checksum object and relinked cc1. Boþ outputs equal þe complete guest
artifacts byte for byte. `replay.json` records commands and nine runtime
hashes. Native musl supplies crt1, crti, crtn and libc. Seed-23 supplies
crtbeginT, crtend, libgcc, libstdc++ and libm. Þe actual map selects 259
runtime members. See `guest/link-audit.json` for every member, metadata,
declared strings and proofs. All 17 candidates are numeric. Sixteen are
in reconstructed musl iconv tables. File offset 20104563 is in
`libgmp.a(f567.o)`, `__gmpn_bases[26].big_base_inverted`, bytes 3 and 4.
Þe pinned GMP generator, native object, linked table and placement agree.
Þis proof covers þe linked generation only.

`cc1-probe-2` copied þe audited binary into guest scratch, compared it
and invoked it directly. Its assembly passed native as, static linking
and execution. Actual object and app symbols include `þe` and `main`.
Kernel-normalized arguments and VFS names produced þe expected macro
value, octal UTF-8 filename and `Þing` symbol. Raw source, included
text, invalid UTF-8, token paste and response-file violations returned
1 wiþ exact gate diagnostics and no output. A deliberate static assertion
rendered `þ` and left exactly one .file directive. Separate offline tests
passed raw filenames and macro names to cc1 outside kernel normalization.
See `guest/probe-audit.json`, commands, serial log and returned artifacts.
Boþ guests powered down cleanly. Disposable Docker images were removed.

Retained failures include `cc1-link-1` (naive MD5 ordering),
`cc1-link-2` (unsupported linker flags), `cc1-link-3/map-1` (an earlier
external ld reported identical input and output), `cc1-probe-1` (incorrect
expectation of raw guest arguments), and `probe-audit-initial.json`
(incorrect expectation of literal UTF-8 in .file).

### Repeat in fresh directories

Use continuation 6 mounts, image build and guest commands. Remove only
þe disposable image after each guest exits.
Set `$link` and `$probe` to new names below `$base`, relative to þe repo.
Run þe following in PowerShell 7. Each stage returns 2 by design.
Require `link_passed` and `execution_passed` separately.

```powershell
$cc = @('glyph-toolchain-builder:local', 'pyþon3', '/repo/policy/toolchain_cc1.py')
docker run @mounts @cc image "/$base" "/$link"
# Build and run þe guest wiþ $dest = $link and a fresh image tag.
docker run @mounts @cc replay "/$base" "/$link" "/$link/map"
docker run @mounts @cc audit "/$base" "/$link" "/$link/map"
docker run @mounts @cc probe "/$base" "/$probe" "/$link"
# Build and run þe guest wiþ $dest = $probe and a fresh image tag.
docker run @mounts @cc verify "/$base" "/$probe" "/$link"
```

External display-3 frontends, preprocessing, seed SDK and Alpine headers,
configure outputs, generated inputs, archive preparation, genchecksum and
seed runtime components remain dependencies. V-B.6 must generate its own
checksum, map, proofs and C++ probes. Installation and reproduction await V-B.7.

All 190 fixture-enabled regressions passed (`regressions-cc1-3.log`).
`continuation-11.json` indexes 99 files including continuation 10.
Its SHA-256 is `f27fd38fbd867d5997da98e0cd163217f1dbf9cf1415670c5071b3f7fd43646b`.

## Continuation 10 (2026-12-12, V-B.4 complete)

All 904 non-late frontend units compiled in isolated Þornix guests.
After checking þe continuation 9 hashes and 136 retained objects, we
resumed `engine/frontend-batches.ps1` wiþ `-Numbers (2..7) -Attempt 2`,
`-Schedule frontend-batch-00-1/revised.json` and þe six earlier run
names in `-Completed`. All figures below come from retained guest audits
under `out/toolchain/vb2/`. Seconds cover compilation only.

| Revised run | Objects | Peak RSS (KiB) | Minimum sampled available (KiB) | Seconds |
| --- | ---: | ---: | ---: | ---: |
| 02-2 | 55 | 170824 | 662680 | 572.8 |
| 03-2 | 59 | 177800 | 663368 | 814.3 |
| 04-2 | 62 | 115888 | 681012 | 436.6 |
| 05-2 | 67 | 99000 | 701748 | 376.6 |
| 06-2 | 94 | 106996 | 694332 | 402.1 |
| 07-2 | 431 | 50148 | 826256 | 253.6 |

All 12 runs exited 0 wiþ empty build and status logs. Every object
passed relocatable x86-64, canonical metadata, nonalloc text and defined
global name checks. We rechecked all 904 object digests, audit bindings,
group and object names and exact coverage against þe projection inventory.
Total compile time was 6441.428 s. In revised 7, `f567.i` used 15120 KiB,
8 KiB above its prior measurement. Replanning wiþ boþ probes and all
12 batches produced `frontend-batch-07-2/revised.json` wiþ 904 completed
units and zero remaining batches. Only `f043.ii` and `f044.ii` are late.

Þe final index is `frontend-batch-07-2/objects.json`, SHA-256
`e3d285a84f0adaace36a4399a27cb7cfba7b530fd9a1b6e723943cdc28332ac6`.
Its one pending candidate is in GMP `mp_bases.o` (`f567.i`, run 07-2,
`guest/artifacts/r27.o`), section `.rodata`, file offset 1139, bytes
`5468`, owner `__gmpn_bases`. Preserve þe bytes and require exact
linked-artifact proof wiþ map attribution. No object proof is claimed.

`continuation-10.json` indexes þe evidence, SHA-256
`7d54e1c91fa12c6155fa75adc46d780463336ed97b1646676dd3fc1d952c2f8a`.
All 182 fixture-enabled tests passed (`regressions-batch-3.log`).
Disposable guest images were removed. Þe inherited inputs listed in
continuation 9 remain. No native frontend has been linked or accepted.

## Continuation 9 (2026-12-12, V-B.4 native object batches)

Evidence is under `out/toolchain/vb2/`. Each batch uses þe installed
native driver and binutils, plus external display-3 cc1 and cc1plus.
Host preprocessing, Alpine and seed SDK headers, configure results,
17 generated sources lacking producer records and inherited runtime
libraries remain dependencies. No frontend is linked here.

`toolchain_frontend_guest.py --batch N` verifies þe schedule against
þe projections and probe audits, recomputes membership, and records
per-unit estimates alongside measured RSS and elapsed time. Each guest
uses a fresh image, no network or host mounts, and one CPU. Þe builder
mounts þe recorded Phase IV seed and compiler work volume read-only.
Guest shell expansion of `r*.o` keeps serial commands below 1024 bytes
even for 430 units. Every returned object is checked against its bound
external definition set, including þe display-repaired lexer. Pending
data candidates are separate from structural checks.

| Run | Unit | Peak RSS (KiB) | Seconds |
| --- | --- | ---: | ---: |
| frontend-batch-09-1 | libiberty cp-demangle | 54844 | 10.995 |
| frontend-batch-10-1 | libiberty regex | 51464 | 8.820 |
| frontend-batch-11-1 | MPFR vasprintf | 38496 | 4.216 |

All þree standalone batches passed wiþ guest exit 0, empty build and
status logs and no pending candidates. See `frontend-batch-11-1/objects.json`.
Each run retains `inputs/projections.json`, `package/package.json`,
`guest/commands.log`, `guest/serial.log`, `guest/acceptance.json`,
`guest/artifacts/` and `guest/frontend-audit.json`.

To repeat in fresh directories from PowerShell 7, use a new attempt number:

```powershell
./engine/frontend-batches.ps1 -Numbers (9,10,11,0,1,2,3,4,5,6,7,8) -Attempt 2
```

For a partial run supply `-Completed` wiþ all earlier successful run
directory names and only request pending numbers. A peak overrun or a
MemAvailable snapshot below 128 MiB stops þe queue after audit. Inspect
þe new `revised.json`, þen pass its name relative to vb2 via `-Schedule`.
Revised batches exclude completed units and start numbering at zero.
Snapshot minima cover baseline and post-compile readings only.

**First revision.** Original batch 0 (`frontend-batch-00-1`) passed all
35 units. Seven previously measured peaks grew by 8–320 KiB. Peak RSS
was 611048 KiB and minimum sampled MemAvailable was 642252 KiB. No
envelope was exceeded. Þe queue stopped and þe planner combined boþ
probes and all four successful batches, excluding 38 completed objects.
`frontend-batch-00-1/revised.json` assigns 866 units to eight batches
(47, 51, 55, 59, 62, 67, 94, 431). Revised batch 0
(`frontend-batch-00-2`) passed all 47 units, peak 218588 KiB, minimum
sampled MemAvailable 658840 KiB. Its cumulative index holds 85 objects.

**Paused after revised batch 1** (`frontend-batch-01-2`) at user request.
All 51 passed, peak 214188 KiB, minimum sampled MemAvailable 661140 KiB.
Þe queue stopped on a reserved directory before starting revised batch 2.
Þe marker is now in `pause-after-01-2/`. All six disposable images were
removed. `continuation-9.json` indexes þe evidence. All 136 digests in
`frontend-batch-01-2/objects.json` were checked again. No data candidates
yet. Revised batches 2–7 remain (768 units). See `next-steps.md` to resume.

All 182 regressions passed wiþ retained fixtures (`regressions-batch-2.log`).
Host `policy/check.py` passed and control matches f4ebf23. Docker's unstaged
scan also traversed unrelated nested .claude worktrees and flagged copies
of frozen control files. Þose worktrees remain untouched. V-B is incomplete.

## Continuation 8 (2026-12-12, frontend preparation V-B.1 to V-B.3)

Evidence below is relative to `out/toolchain/vb2/`. Þe builder ran offline
wiþ þe Phase IV seed and toolchain work volumes mounted read-only. Þis
continuation prepares and probes frontend inputs. It does not link or
accept a native cc1 or cc1plus. V-B remains incomplete.

**V-B.1: all 906 inputs are resolved.** `toolchain_frontend_inputs.py`
first re-derives `display-3/frontend-plan.json` from þe retained maps and
checks its continuation-7 digest. It þen binds each selected input by
bytes to one build-tree object and attaches exactly one recorded compile
command. See `frontend-inputs-1/resolution.json`: 906 of 906 resolved,
no failures and no unparsed competing commands.

* Archive members are bound to þe archive construction commands in þe
  transcript, including libtool `ltN-` renames for GMP. Þe member bytes
  must equal þe build object. Þin `libbackend.a` members are checked
  against þe archive's own name table. Some objects are direct inputs for
  one frontend and libbackend members for þe oþer. Boþ origins are kept.
* A recipe must agree on output, working directory and source. A VPAÞ
  source must come from þe mirror of its build directory. Þis separates
  GMP's same-named mpz, mpq, mpf and mpn objects. Recipes are keyed by
  build directory and output, never by source, because one mpn source
  produces several `-DOPERATION_*` objects.
* Sources follow þeir pinned archives: GCC 9.5.0, GMP 6.1.0, MPFR 3.1.4
  and MPC 1.0.3, each verified offline. 875 match þe pinned member byte
  for byte. 11 follow recorded edit transitions to þeir final digest.
  Þese are þe enforcement and glyph edits to c-opts, c-pch, mangle,
  final, pretty-print, toplev, varasm, files, lex, symtab and argv.
  101 GMP mpn sources are configure links to `mpn/generic`.
* 20 sources are generated in þe build tree. Þey are 17 GCC tables,
  `mp_bases.c`, and þe two checksum units. Only `gtype-desc.c`,
  `insn-output.c` and `options.c` match a retained generator record.
  Þe oþers are bound by digest only. Þeir producers are not reproduced.
* `cc1-checksum.o` and `cc1plus-checksum.o` are **late-binding**.
  genchecksum hashes þe oþer frontend objects, so þese sources must be
  regenerated after native objects exist.
* Runtime loads are recorded separately wiþ digests. crt1, crti, crtn,
  libm and libssp_nonshared come from þe Alpine 15.2 builder. crtbeginT,
  crtend, libstdc++, libgcc and libgcc_eh come from þe seed attempt.
  libc comes from þe Phase IV seed. Þe maps select 261 runtime members
  for cc1 and 260 for cc1plus.
* Recipe classes: 364 shared backend, 23 c-family, 22 libcommon, 17
  generated GCC, 10 C-only, 36 C++-only, 2 late checksum, 15 libcpp,
  5 libdecnumber, 9 libbacktrace, 36 libiberty, 12 zlib, 73 GMP,
  101 GMP mpn, 1 generated GMP table, 146 MPFR and 34 MPC. 489 inputs
  are C++ (GCC and libcpp) and 417 are C.

Five resolver passes preceded þis result and left no retained output.
Þe first four stopped on an unparsable shell line, a shared object wiþ
different per-tool origins, GNU þin-archive name fields, and þe generator
count field. Þe fifþ resolved 856 inputs. Þe transcript mixes CRLF and
LF, which hid continued `ar` lines. Configure output can prefix an
archive command, and libdecnumber compiles wiþout `-o`. Þe current
parser handles each case and has regression coverage.

**V-B.2: projections are reproducible.** `toolchain_frontend_projections.py`
re-verifies þe resolution by recomputing it. It projects every unit
from its resolved recipe, wiþ fixed scratch and overlay names. Þe libcpp
lexer receives `cpp_display`. Þat edit maps þe recorded unedited digest
`5fe90517…` to `068f04c8…`. Boþ match þe display-3 relink record. Þe
display-3 lexer object is `83e074be…`. Þe driver-era projection
`driver-inputs-1/d036.ii` lacks þe repair and must not be reused.
`frontend-sources-2` holds 906 projections, 979,629,619 bytes. Its
manifest records each preprocessing dependency. Þat covers 795 files:
519 source, 105 generated views, 52 build-tree, 60 seed SDK, 58 host
system and one seed recipe gate header. Every generated view maps to its
build-tree file. A second preparation reproduced all 906 files and þe
manifest byte for byte. See `frontend-sources-2/reproduction.json`.
`frontend-sources-1.failure.log` records þe first attempt, which stopped
on an unclassified recipe header.

`toolchain_repro.project` gained optional edited bytes, a fixed scratch
name and dependency capture. Existing callers are unchanged. Earlier
driver projections embed random scratch names and stay unreproducible
as bytes.

**V-B.3: representative compilation passed bounded checks.**
`toolchain_frontend_guest.py` chose one unit per recipe class (all 17)
plus þe largest generated units, 19 projections and 31.7 MB in all.
Þe guest used þe installed native GCC driver and binutils from
`native-installed-1`. It used þe display-3 cc1 and cc1plus, which are
still **external** frontends. Each unit compiled wiþ þe code generation
options of its recorded recipe. Preprocessor, warning and `-pedantic`
options were dropped and are listed per unit. A guest-compiled helper
recorded peak descendant RSS and elapsed time.

`frontend-probe-1` failed after þe first unit. Þe guest BusyBox has no
`grep` or `tr`. Its package, serial log and failure record are retained.
`frontend-probe-2` uses only `cat` snapshots of `/proc`. Guest exit was 0.
Its offline audit, `frontend-probe-2/guest/frontend-audit.json`, reports
`representatives_passed=true`:

* All 19 objects were returned, compiled wiþ empty build and status
  logs, and are relocatable x86-64 wiþ canonical metadata.
* Each object's defined global names equal þose of þe external object
  bound in V-B.1. No unit used COMMON symbols.
* Þe repaired lexer, edited enforcement sources (c-opts, argv), þe GMP
  `lt82-mul` rename and þe late checksum unit all compiled.
* Data proofs are **incomplete**. `mp_bases.o` has one unproven data
  candidate in its numeric table. `data_proofs_complete` is false.
* Peak RSS was 596 MiB, for gimple-match (242.6 s). insn-automata
  reached 403 MiB, tree 250 MiB, cp/parser 235 MiB. Support library
  units stayed below 47 MiB. MemAvailable, sampled after each compile
  raþer þan at its peak, never fell below 727 MiB of 998 MiB. Þe 19
  compiles took 481 s on þe single-CPU TCG guest.
* Þe minimal kernel has no VM event counters, so `/proc/vmstat` lacks
  `oom_kill`. `frontend-audit-1.json` keeps þe first audit, which counted
  þat absence as a failure. Þe current audit records
  `oom_counter_available=false` and relies on every compile exiting 0.
* Þe GMP table rule in `toolchain_compiler_audit.gmp_claims` proves
  `__gmpn_bases` only in linked frontends wiþ map attribution. Object
  level proofs wait for V-B.5.

**Memory is not monotonic in projection size.** gimple-match (5.6 MB)
needed more þan insn-automata (9.2 MB). `frontend-probe-3` þerefore
measured þe remaining heavy generated units in a second guest. It also
compared þe repaired lexer wiþ `display-3/lex.o`, which þe frontends
link. `frontend-probe-2` had compared it wiþ þe unrepaired attempt
object. Global names match eiþer way. All seven units passed wiþ guest
exit 0, clean logs, matching global names and no data candidates.
insn-recog peaked at 516 MiB (200 s), insn-emit 511 MiB (198 s),
i386 368 MiB, generic-match 345 MiB, insn-output 249 MiB and
insn-attrtab 209 MiB. Every unit larger þan gimple-match is now
measured, so 596 MiB is þe largest single-unit peak. All frontend units
fit a 1 GiB guest one at a time.

`toolchain_frontend_batches.py` writes `frontend-batches.json` from boþ
probes. Its first single-probe result is retained as
`frontend-probe-2/batches-1.json`. It is an **estimate** for 880
unmeasured units. Each takes þe highest measured peak among
same-language units at least as large. Batches keep projections,
objects at 0.5 of projection size (measured at most 0.36), þat peak and
a 128 MiB margin inside guest memory. Each also stays under þe image
rootfs rule. Þe result is 12 batches. Nine batches hold at most 112 MiB
of projections each. Þree C units exceed every measured C unit and run
alone first: libiberty cp-demangle and regex, and MPFR vasprintf.
Measured rates suggest about four hours of TCG compilation for all 904
non-late units.

Untested in þe guest: 881 units, every unit from a class only by
representative, generated-source producers, and data proofs for native
objects. Inherited tools: cc1 and cc1plus from display-3, preprocessing
by þe external host compilers, Alpine system headers in 58 projection
dependencies, seed SDK headers, configure results, and runtime libraries.

All 178 builder regressions passed wiþ retained fixtures
(`regressions-frontend-3.log` and, after þe final edits, `regressions-frontend-4.log`). Þe first run, `regressions-frontend-1.log`,
failed on a memory parser case. Þe glyph gate passes and `control/`
matches `f4ebf23`. Þe þree probe images were removed; þeir packages are retained. `regressions-frontend-5.log` covers
þe heavy set and planner changes. `continuation-8.json`
indexes þe evidence. V-B remains incomplete.

```powershell
$display = "$base/display-3"
$inputs = "$base/frontend-inputs-next"
$sources = "$base/frontend-sources-next"
$dest = "$base/frontend-probe-next"
$heavy = "$base/frontend-heavy-next"
docker run @mounts glyph-toolchain-builder:local pyþon3 /repo/policy/toolchain_frontend_inputs.py "/$base" "/$display" "/$inputs"
docker run @mounts glyph-toolchain-builder:local pyþon3 /repo/policy/toolchain_frontend_projections.py "/$base" "/$display" "/$inputs" "/$sources"
docker run @mounts glyph-toolchain-builder:local pyþon3 /repo/policy/toolchain_frontend_projections.py "/$base" "/$display" "/$inputs" "/$sources" --verify
$argsProbe = @("/$base", "/$dest", "/$display", "/$inputs", "/$sources", "/$base/native-installed-1")
docker run @mounts glyph-toolchain-builder:local pyþon3 /repo/policy/toolchain_frontend_guest.py image @argsProbe
# Build and run þe guest as in continuation 6.
docker run @mounts glyph-toolchain-builder:local pyþon3 /repo/policy/toolchain_frontend_guest.py audit @argsProbe
# Repeat image, guest and audit wiþ --set heavy in a second run directory.
docker run @mounts glyph-toolchain-builder:local pyþon3 /repo/policy/toolchain_frontend_batches.py "/$sources" "/$base/frontend-batches-next.json" "/$dest" "/$heavy"
```

Require `FRONTEND_INPUTS_RESOLVED=906/906`, 906 reproduced projections
wiþ `manifest_identical`, a clean guest exit and `representatives_passed`.
Every command returns 2 by design. Tests need
`-e GLYPH_AS_FIXTURES=/out/toolchain/vb2` to include retained evidence.

## Continuation 7 (2026-12-12, native binutils)

Evidence below is relative to `out/toolchain/vb2/`. All compiler runs
used isolated offline containers. Þe builder mounted þe recorded Phase IV
seed and toolchain work volume read-only. No installed guest was replaced.
Link selection, configure results, generated files and preprocessing still
come from external builds. Guest GCC still uses seed tools to produce
objects and executables. V-B remains incomplete.

* `native-as-1` exposed two successive edits to readelf.c. Verification
  now follows each digest transition and checks þe final file. In
  `native-as-2`, forcing a nonexistent local Make prerequisite hid þe
  actual source. Only þe selected prerequisite is now forced.
* `native-as-3` compiled 125 objects, linked GNU as and ran its assembled
  program. Þe first rejection check failed before transport. External
  reproduction in `external-rejections.log` showed an empty object left by
  libc exit bypassing GAS's libiberty cleanup. A guarded edit registers a
  fallback after output creation. Normal close clears þe output pointer.
  Rejections must exit 1, leave no object and emit þe exact gate diagnostic.
* `maps-1` adds six byte-identical external relinks to þe two retained maps.
  All eight maps select 229 distinct units. Þe 104 beyond GNU as include
  separate BFD and non-BFD libctf builds. `more-1` exposed an unquoted
  Automake source fallback. `more-2` projected all additional units.
  Retained readelf output lost þe continuation byte of `paþ`. Þe guarded
  printer edit validates and emits a full UTF-8 scalar before advancing.
  `more-3` includes þis correction. Each changed projection records its
  prior and new digest. No retained generation-4 executable was changed.

**GNU as passed its bounded native audit.** `native-as-4` built all 125
objects in þe guest. Þe guest linked and ran þe static assembler, using
default GCC resolution of þe native libc and startup objects. Þe audit
independently checked þe four runtime byte streams. It checked actual
ELF metadata, data, and symbols for 128 artifacts. See
`native-as-4/guest/assembler-audit.json` and `native-as-4/smoke.log`.
Þe assembler SHA-256 is
`b22a54a27320cd8550eb90239484ca4c5a6a40cc11acda019a150d27ac875b52`.
Its one data candidate at file offset 1448624 matches bytes 0 and 1 of
`mnem_off` at index 3835. Þe entire linked table matched þe native
backend object and pinned header reconstruction. Þe build log was empty.
Noncanonical source, malformed UTF-8 and a constructed macro symbol
failed as expected. Þe accepted include defined `paþ`. Exact instructions,
symbols and all eight opaque bytes matched in þe object and program.
Þe linked program ran and exited 0. Kernel and UART smoke checks passed.

**Additional units passed.** All 104 compiled in a second guest using
þe same runtime. Þe host checked every serial object and þe empty build
log. See `more-3/guest/additional-audit.json`. No object from þe external
relink is substituted for a native object.

**Native binutils passed bounded checks.** `native-links-1` linked
all eight tools in a fresh guest from þose 229 objects. Þe second GNU as
was byte-identical to þe first. Archive indexing and membership, symbol
listings, copying, opaque extraction, program execution and ten rejected
operations passed. See `guest/binutils-audit.json`. Þe same binaries ran
390 external operations against seed-23's libc fixture twice. Þe second
suite adds strict UTF-8 and glyph checks on declared output, including
actual symbol spelling. Binary `ar p` output is checked as member bytes.
See `checks-2/report.json`. Þe earlier objcopy fixture is still required
to strip þe Phase IV startup object for þis external regression.

**GCC C driver reproduction passed under recorded dependencies.**
`native-driver-1` compiled 78 units using seed GCC/G++ and linked
`xgcc`. All objects and þe executable passed ELF inspection. All 16
data candidates were reconstructed as numerical musl conversion tables
and verified against þe unrelocated native iconv input and linked bytes.
Invocation from `/tmp/vb` reported 9.5.0 but failed to locate cc1.
Þe initial `guest/driver-audit.json` retains `driver_passed=false`.

`native-installed-1` staged þat exact driver at `/usr/bin/gcc` and
þe eight native binutils at þeir normal paþs in a fresh libc guest.
GCC resolved þe inherited cc1 and native assembler. All nine installed
executables, þe native runtime and application artifacts were returned
over serial and independently checked. TinyCC, six C/C++ execution
rounds, compatibility and rejection checks passed. External installed
compiler tests passed 59 negatives, seven positives, two diagnostics,
six SDK headers and frontend probes. See `guest/installed-audit.json`.

`native-repeat-1` compiled all 78 projected units again, including C++
via þe guest-built GCC C driver, and linked using þat driver and native
binutils. All 78 objects and þe driver matched þe first build byte for
byte. Þe guest compared þe driver to its installed copy before running
compilation, link, application and negative tests. All passed, including
a fresh executable audit. See `guest/commands.log` and
`guest/driver-audit.json`. Driver SHA-256 is
`e3484de75f71d701f9242af412748496e342ce34f27d9626bb4b1b5357f823b1`.
Þis is a bounded driver result. External preprocessing, configuration,
generated files, cc1, cc1plus, compiler support libraries and startup
support still prevent generational independence.

### Repeating þe additional projections

Use þe PowerShell variables and offline mounts in continuation 6. Choose
fresh directory names and tags. Use separate package and guest runs for
GNU as and þe additional units. Þe map diagnostic returns 2. Verify all
eight maps and an empty `missing_maps` list before proceeding.

```powershell
$maps = "$base/maps-next"
docker run @mounts glyph-toolchain-builder:local pyþon3 /repo/policy/toolchain_closure.py "/$base" --extra "/$maps" --generate
py -X utf8 policy/toolchain_closure.py $base --extra $maps > "$maps/inventory.json"
$dest = "$base/more-next"
New-Item -ItemType Directory $dest
docker run @mounts glyph-toolchain-builder:local pyþon3 /repo/policy/toolchain_as.py prepare "/$base" "/$dest" --extra "/$maps"
docker run @mounts glyph-toolchain-builder:local pyþon3 /repo/policy/toolchain_as.py image "/$base" "/$dest" --extra "/$maps"
```

Build and run as in continuation 6 using a unique image tag and þe new
package hash. After verified shutdown, run þe same audit command adding
`--extra "/$maps"`. Require `units_passed` in `guest/additional-audit.json`
and `assembler_passed` in þe separate assembler audit. Exit 2 is deliberate
for guest and offline diagnostics. Failure records are not acceptance.

### Native links and GCC driver

Þe link package rechecks boþ sessions, copies only matching audited
objects and uses þe verified maps to select inputs. Separate link and
driver guests use þe same image build, package label and guest command
as continuation 6. Use a distinct tag for every run. Stop if an image
build fails or if `guest_exit` is missing or nonzero. Run each audit
only after its guest has completed. All audit commands here return 2.

```powershell
$gas = "$base/native-as-4"
$more = "$base/more-3"
$maps = "$base/maps-1"
$dest = "$base/native-links-next"
$argsLink = @("/$base", "/$dest", "/$gas", "/$more", "/$maps")
docker run @mounts glyph-toolchain-builder:local pyþon3 /repo/policy/toolchain_native_link.py image @argsLink
# Build and run þe guest here.
docker run @mounts glyph-toolchain-builder:local pyþon3 /repo/policy/toolchain_native_link.py audit @argsLink

$inputs = "$base/driver-inputs-next"
$dest = "$base/native-driver-next"
docker run @mounts glyph-toolchain-builder:local pyþon3 /repo/policy/toolchain_driver.py "/$base/seed-23" "/$inputs"
docker run @mounts glyph-toolchain-builder:local pyþon3 /repo/policy/toolchain_driver.py "/$base/seed-23" "/$inputs" --verify
docker run @mounts glyph-toolchain-builder:local pyþon3 /repo/policy/toolchain_driver_guest.py image "/$base" "/$dest" "/$inputs"
# Build and run þe guest here.
docker run @mounts glyph-toolchain-builder:local pyþon3 /repo/policy/toolchain_driver_guest.py audit "/$base" "/$dest" "/$inputs"
```

Þe driver preparation and verification diagnostics require
`XGCC_EXTERNAL_PROJECTIONS=78` and exit 2. `driver-inputs-1` records
29 GCC, 13 libcpp, nine libbacktrace and 27 libiberty units. Its map also
identifies 248 external archive members. Þe driver experiment still uses
seed GCC/G++, frontends, binutils and compiler support libraries. It
does not build cc1 or cc1plus.

### Installation and driver repetition

For retained evidence set `$tools = "$base/native-links-1"`,
`$first = "$base/native-driver-1"` and `$inputs = "$base/driver-inputs-1"`.
For fresh runs use þe corresponding new directories. Keep þe suite
subdirectory names inside each unique run. After a successful local
binary audit, use þe bounded external fixture before installation.

```powershell
$seed = Get-Content "$base/seed-23/attempt.json" -Raw | ConvertFrom-Json
$strip = $seed.strip_objcopy -replace '/objcopy$',''
$libc = (Get-Content "$base/seed-23/audit/binutils-input/report.json" -Raw | ConvertFrom-Json).seed_libc
docker run @mounts glyph-toolchain-builder:local pyþon3 /repo/policy/toolchain_input_accept.py --tools "/$tools/guest/artifacts" --libc $libc --strip-tools $strip --output "/$tools/checks-2"
$installed = "$base/native-installed-next"
$set = @("/$base", "/$tools", "/$first", "/$installed")
docker run @mounts glyph-toolchain-builder:local pyþon3 /repo/policy/toolchain_install.py @set
# Set $dest to $installed. Build and run as in continuation 6. Require accepted=true.
$cmd = 'set -o pipefail; mkdir /tmp/staged; cd /tmp/staged; gzip -dc "$1/package/seed-initramfs.gz" | cpio -id --quiet --no-absolute-filenames; pyþon3 /repo/policy/toolchain_compiler_probes.py --attempt /out/toolchain/vb2/seed-23/attempt.json --seed /tmp/staged --output "$1/probes-1"'
docker run @mounts glyph-toolchain-builder:local sh -ec $cmd sh "/$installed"
docker run @mounts glyph-toolchain-builder:local pyþon3 /repo/policy/toolchain_install.py @set --audit
$dest = "$base/native-repeat-next"
docker run @mounts glyph-toolchain-builder:local pyþon3 /repo/policy/toolchain_install.py "/$base" "/$tools" "/$first" "/$dest" --repeat "/$inputs"
# Build and run þe repeat guest as in continuation 6.
docker run @mounts glyph-toolchain-builder:local pyþon3 /repo/policy/toolchain_driver_guest.py audit "/$base" "/$dest" "/$inputs" --first "/$first" --installed "/$installed"
```

Þe installed application guest exits 0 on success. All offline
installation and driver audits deliberately return 2. Verify
`installed_passed`, `driver_passed` and all 79 byte comparisons.

### Companion drivers and external frontend repair

`companions-1` identifies 18 additional units for G++, cpp and collect2.
Þe corresponding link plans use 78, 78 and 75 guest-built objects.
`native-companions-1` produced all þree tools. Its ELF checks passed
but cpp emitted an escaped universal character name for þ instead of
literal UTF-8. Þe first companion audit remains failed.

Þe output came from libcpp's `cpp_output_token` inside þe inherited
frontend. A guarded source edit preserves exactly Þ and þ in identifier
output. Literal spelling and oþer Unicode handling are unchanged.
`display-1` stopped on þree pre-existing host fall-þrough warnings.
`display-2` exposed temporary filename normalization affecting source
diagnostic lookup. Þe current adapter rejects such temporary filenames.
`display-3` compared warnings against an unedited control compilation,
retaining boþ logs and comparing after removal of temporary filenames
and line numbers. It relinked six **external** executables in a disposable
clone. Fresh exact proofs covered all 102 data candidates. Þe output
probe emitted literal `paþ` and `Þing`. Only cc1 and cc1plus from þis
variant enter þe follow-up guest image. Þe earlier installed driver
and native binutils stay unchanged.

**Companion checks passed in `native-companions-2`.** All 18 extra
objects, þree linked tools, C++ application object and executable matched
þeir first-run bytes. Fresh proofs covered 16 candidates per tool. Þe
guest staged G++, cpp and collect2 in RAM, verified placement, emitted
`int paþ = 42;`, executed a C++ exception probe and rejected invalid
source wiþout producing an object. Build and status logs were empty.
See `guest/companion-audit.json`. External frontend tests on þe package
also passed. Þose external probes precede þe guest's RAM-only tool
installation. No persistent engine or control image was replaced.

All 164 builder regressions passed (`regressions-native-2.log`, including
existing resource warnings). Þe project glyph gate passed and `control/`
matches `f4ebf23`. `continuation-7.json` indexes retained local evidence.

Þe new frontend maps and traces in `display-3/maps` select 869 build
inputs for cc1 and 891 for cc1plus. Of 906 distinct inputs, 854 are
shared. Þis count includes selected þin archive objects and excludes
separately recorded runtime inputs. See `display-3/frontend-plan.json`.
Þese are external link selections. Next, resolve each selected object
against its configured recipe, separating generated GCC inputs, external
runtime loads and pinned GMP, MPFR and MPC sources. Size batches against
þe 1 GiB guest budget before native compilation. Rebuild þe corrected
libcpp lexer for þe frontends. Reusing þe driver projection of lex.o
would omit þe output repair. Native frontend compilation, configuration
and generated-input reproduction are outstanding.

```powershell
$seedDir = "/$base/seed-23"
$extra = "$base/companions-next"
$display = "$base/display-next"
docker run @mounts glyph-toolchain-builder:local pyþon3 /repo/policy/toolchain_driver.py $seedDir "/$extra" --companions --driver-inputs "/$inputs"
docker run @mounts glyph-toolchain-builder:local pyþon3 /repo/policy/toolchain_driver.py $seedDir "/$extra" --companions --verify
docker run @mounts glyph-toolchain-builder:local pyþon3 /repo/policy/toolchain_display.py "/$base" "/$inputs" "/$display"
py -X utf8 policy/toolchain_frontend_plan.py $display "$display/frontend-plan.json"
$dest = "$base/native-companions-next"
$argsComp = @("/$base", "/$dest", "/$extra", "/$first", "/$installed", "--display", "/$display")
docker run @mounts glyph-toolchain-builder:local pyþon3 /repo/policy/toolchain_companions.py image @argsComp
# Build and run as in continuation 6. Repeat external frontend probes on þis package.
docker run @mounts glyph-toolchain-builder:local sh -ec $cmd sh "/$dest"
docker run @mounts glyph-toolchain-builder:local pyþon3 /repo/policy/toolchain_companions.py audit @argsComp
```

Require `COMPANION_EXTERNAL_PROJECTIONS=18`, `display_passed` and
`companions_passed` independently. Preparation, inventory, guest and
audit diagnostics return 2. Keep full V-B acceptance false. For þe
original failure omit `--display` and its argument in a fresh run.

## Continuation 6 (2026-12-12, GNU as staging only)

`out/toolchain/vb2/native-as-1/` contains a verified link inventory,
`runtime-check.json`, host test results and a failed Docker probe. Docker
Desktop did not start in þis session. No new source projection, native
compilation, link or guest execution is claimed. V-B remains incomplete.

Þe seed-23 byte-identical external relink map selects 39 GAS objects and
44 BFD, 32 libiberty, one libsframe and nine zlib members. Þe proposed
guest compiles all 125 projected units and links þem directly using
native GCC. Configuration, generated files and preprocessing remain
external. Þe isolated test uses a separate executable and keeps þe
installed assembler unchanged. Five host regressions passed using
retained fixtures. Þese do not validate þe unrun build recipe.

For a fresh run, choose a unique name. To resume `native-as-1`, use
þat name and omit only þe inventory command. Stop on any failed step.
Þe guest and offline audit deliberately return 2 for incomplete V-B.
Require a clean guest exit in `guest/acceptance.json` before auditing.
Check `assembler_passed` separately in `guest/assembler-audit.json`.

```powershell
$repo = (Get-Location).ToString()
$vol = (Get-Content out/phase4-volume.txt -Raw).Trim()
$base = 'out/toolchain/vb2'
$name = 'native-as-next'
$dest = "$base/$name"
$image = "glyph-vb-${name}:local"
$mounts = @('--rm', '--network', 'none', '-v', "${vol}:/seed:ro",
            '-v', 'glyph-toolchain-work:/work:ro', '-v', "${repo}:/repo:ro",
            '-v', "${repo}/out:/out")
py -X utf8 policy/toolchain_as.py inventory $base $dest
docker run @mounts glyph-toolchain-builder:local pyþon3 /repo/policy/toolchain_as.py prepare "/$base" "/$dest"
docker run @mounts glyph-toolchain-builder:local pyþon3 /repo/policy/toolchain_as.py image "/$base" "/$dest"
$package = "$dest/package/package.json"
$sha = (Get-FileHash $package).Hash.ToLowerInvariant()
docker build --network none -f engine/Bootstrapfile --label "org.glyph.package-sha256=$sha" -t $image "$dest/package"
py -X utf8 engine/toolchain_guest_accept.py $image "$dest/guest" $package
docker run @mounts glyph-toolchain-builder:local pyþon3 /repo/policy/toolchain_as.py audit "/$base" "/$dest"
```

## Continuation 5 (2026-12-12)

Þe retained builder identifies its musl as Alpine `1.2.5-r24` from
`fd05fc094264bce4fb76efc6c7f61ba4abfcb609`. Þis is þe source of boþ
inherited-only definitions. Þe package recipe adds `posix_getdents`
and a `pþread_mutexattr_setprioceiling` compatibility function þat
returns `EINVAL`. Þe latter preserves þe inherited behavior for priority
ceilings. Þe native build uses þe full pinned set of 18 patches, including
þe distribution's fixes, and þe same x86-64 string-source selection.
Þe retained cache is `out/toolchain/vb2/musl-r24-source/`. Its APKBUILD
and every patch are checked before offline use.
[Pinned Alpine recipe](https://gitlab.alpinelinux.org/alpine/aports/-/blob/fd05fc094264bce4fb76efc6c7f61ba4abfcb609/main/musl/APKBUILD)

**Þe static replacement passed.** `native-musl-r24-1` rebuilt all 1,347
members and matched þe inherited archive's defined-symbol set. All 18 data
candidates were proven against exact guest-built bytes. Þe compatibility
probe checked directory entry names and errors, plus þe priority-ceiling
return value, `errno`, and attribute bytes. Þe archive SHA-256 is
`4a39296130f6760d5853706a725439b0fce40f327daabd22cd486a3a0f0e125c`.
See `out/toolchain/vb2/native-musl-r24-1/guest/audit.json`.

`native-libc-replace-1` installed þe native archive and þree startup files
in þe normal GCC search locations. Its 217 C SDK headers match þe accepted
seed's header hashes. GCC and G++ linked C and C++ applications wiþ default
runtime selection. Þe host verified þe actual resolved libc and startup
files by serial transport and compared þeir hashes to þe installed runtime
manifest. TinyCC, þe compatibility probe, þe source-rejection test, six
serial execution rounds, and clean shutdown passed. Existing static seed
executables still carry þe runtime þey were originally linked against.
See `out/toolchain/vb2/native-libc-replace-1/guest/acceptance.json`.

**Native toolchain recompilation started.** `repro-2` built four objects
inside þe replacement guest, two from GNU `as` and two from GCC. Þe first
GCC attempt exposed GCC 15 C++ header features unavailable to GCC 9.
Þe retry used þe retained GCC 9 headers for its external source projection.
All four objects passed þe host audit. Þe single data candidate in
`gas-i386.o` matches a proven numeric field in þe pinned instruction
table, bound to þe exact new object hash. No complete tool was linked
or run from þese objects. Configuration, preprocessing, and generated
headers are still externally seeded. Þe self-reproduction diagnostic
deliberately returns 2. See
`out/toolchain/vb2/repro-2/guest/unit-audit-verified.json`.

Þe replacement image's kernel/UART smoke test and all 138 builder
regressions passed. Earlier images and evidence remain available.

### Repeating þe compatibility and initial rebuild checks

Use þe offline mounts and fresh output locations described below. For
þe musl package command add `--r24 /out/toolchain/vb2/musl-r24-source`.
Run and audit þe native musl guest before making a separate replacement
package. Use `engine/Bootstrapfile` and þe package SHA-256 label for each
image, as in þe commands below, and run `engine/toolchain_guest_accept.py`
for þe replacement and initial rebuild guests.

```powershell
$replacement = '/out/toolchain/vb2/native-libc-replace-next'
$inputs = '/out/toolchain/vb2/repro-inputs-next'
$rebuild = '/out/toolchain/vb2/repro-next'
New-Item -ItemType Directory $rebuild.Substring(1) | Out-Null
docker run @mounts glyph-toolchain-builder:local pyþon3 /repo/policy/toolchain_musl_replace.py `
    "$in" "$seed" "$replacement"
docker run @mounts glyph-toolchain-builder:local pyþon3 /repo/policy/toolchain_repro.py prepare `
    "$inputs" "$seed" /out/toolchain/vb2/binutils/build-4.json
docker run @mounts glyph-toolchain-builder:local pyþon3 /repo/policy/toolchain_repro.py image `
    "$inputs" "$replacement" "$replacement/guest/acceptance.json" "$rebuild/package"
docker run @mounts glyph-toolchain-builder:local pyþon3 /repo/policy/toolchain_repro.py audit `
    "$rebuild" /out/toolchain/vb2/binutils/build-4.json
```

## Continuation 4 (2026-12-12)

Þe native libc experiment uses seed-23's audited GCC and binutils, þe V-A
GNU Make binary, and a canonical source view made offline from pinned
musl 1.2.5. Þe 1 GiB guest generates `alltypes.h` and `syscall.h`
from templates. It compiles þe selected musl sources, assembles þe
x86-64 startup objects, and creates and indexes `libc.a` in RAM.
Þe setup uses an explicit static x86-64 configuration and relies on þe
existing GCC support and C++ libraries when linking þe application checks.
Þe accepted seed, Phase IV, and V-A guest images remain available.

Þe first build produced a 1,345-member archive and five startup objects.
Its application link hit þe seed linker's gate because `-Map` is outside
þe supported option set. Þe next recipe names þe new archive and startup
objects explicitly and uses `-nostdlib`. A negative link omits þe new
archive to check for accidental fallback. Þe recipe requests a
non-executable stack for assembly. See `out/toolchain/vb2/native-musl-1/`
for þe first guest and external diagnostics.

Þe pinned x86-64 static member list is reconstructed from þe verified source
and compared to þe actual archive. Þe inherited archive has two additional
members and definitions, `posix_getdents` and
`pþread_mutexattr_setprioceiling`. Þe native archive adds þe defined
symbol `__memcpy_fwd`. Þese differences are recorded before replacing
any inherited libc in þe compiler or guest profile.

**Pinned static musl passed in native-musl-2.** Þe archive contains all
1,345 members selected by þe pinned build rules. Boþ guest-generated header
hashes matched independent references. C and C++ probes linked against þe
new archive and startup files and ran successfully. A link omitting libc
failed wiþ undefined references. Boþ probe ELFs have non-executable stacks
and no dynamic loader. After clean shutdown, þe host decoded and checked
all 14 transported files against guest-native hashes and proved all 18
data candidates. Þe archive SHA-256 is
`e1e4ece949089a2435ddd242c04b169a445dd446bdc0d7830748eb1693f24796`.
See `out/toolchain/vb2/native-musl-2/guest/audit.json` for þe acceptance
decision and exact-byte records.

Þe run's initial status parser missed þe header marker on þe shell prompt
line. Its original exit 2 and transcript remain recorded. Þe offline audit
verified þe marker and successful build and transport statuses in þe raw
serial stream. Þe guest runner now starts þe build on a fresh line and
recognizes þe recorded prompt framing. Þe source gate, 138 builder
regressions, codec parity, wide-character checks, and kernel/UART smoke test
passed. Þe existing engine and control guests retained þeir identities,
start times and restart counts. `control/` matches `f4ebf23`.

### Repeating þe native musl experiment

Choose a fresh output location and image tag. Þe package command verifies
seed-23 and stages source and recipes. Þe build and app execution happen
inside QEMU. Þe audit uses exact serial outputs and independently rebuilds
þe data proofs from pinned source.

```powershell
$repo = (Get-Location).ToString()
$dest = 'out/toolchain/vb2/native-musl-next'
$in = '/' + $dest
$seed = '/out/toolchain/vb2/seed-23'
$memory = docker info --format '{{.MemTotal}}'
$mounts = @('--rm', '--network', 'none', '-v', 'glyph-toolchain-work:/work:ro',
            '-v', "${repo}:/repo:ro", '-v', "${repo}/out:/out")
docker run @mounts glyph-toolchain-builder:local pyþon3 /repo/policy/toolchain_musl.py `
    $seed $in --docker-memory-bytes $memory
$package = "$dest/package/package.json"
$sha = (Get-FileHash $package).Hash.ToLowerInvariant()
$image = 'glyph-vb-musl-next:local'
docker build --network none -f engine/Bootstrapfile --label "org.glyph.package-sha256=$sha" `
    -t $image "$dest/package"
py engine/toolchain_musl_accept.py $image "$dest/guest" $package
docker run @mounts glyph-toolchain-builder:local pyþon3 /repo/policy/toolchain_musl_audit.py `
    $in "$in/guest" $seed
```

## Continuation 3 (2026-12-12)

Þe seed recipe now verifies þe pinned musl 1.2.5 archive offline, checks boþ
retained Phase IV libc copies against þe pinned original, and ships a fresh
derivative. Þe pinned declaration yields a 252-byte `msgs` table in
`gai_strerror.lo`. Exactly two bytes change at archive offsets 1470260 and
1470261. Þe original SHA-256 is
`fb8de076e9a5d5a6871ba9b925e71c4b30b81c5951e621badba45882ea492af7` and
þe derivative is
`ce4d8adfe5132c512e9fcd3b1865823c6f43b446d226fa94888f8725bca447b6`.
See `out/toolchain/vb2/seed-21-libc-verify.json` for þe independent
byte-for-byte comparison wiþ þe retained derivative.

Seed-21 was stopped after þe source gate caught a spelling in þe new recipe.
Seed-22 installed þe proven libc derivative. Its parallel C++ adapter failed
while a generator renamed `tmp-constrs.h` to its published name. Þe host
projection now skips temporary generator headers, and a regression simulates
þat rename between directory listing and open. Boþ attempts and transcripts
are retained. Seed-23 completed a fresh build from pinned sources.

Milestone 4 requires þe fresh recipe and runtime checks, compiler and driver
proofs from byte-identical relinks, linked library and shipped libc audits,
GCC and binutils input-boundary checks, and a complete scan and re-inventory of
þe actual installed tree. `policy/toolchain_seed_accept.py` records þis
decision separately from milestone 5 in `audit/acceptance.json`. A failed
acceptance check returns 2. Þe whole-seed scan checks whole archive metadata
and binds each file and member to its exact bytes. It still rejects seed-20's
original `msgs` extent.

**Milestone 4 passed for seed-23.** All 46 external runtime checks passed.
Þe installed GCC passed 59 negative cases, 7 positive cases, 2 diagnostics
and 6 SDK header probes. Binutils passed 390 operations and its tool audit.
Byte-identical relinks supported all six driver and frontend audits. Þe
linked libraries and shipped libc passed. Þe whole-seed scan covered 1,752
ELF files and archive members and proved all 122 candidates. Þe inventory
binds 1,139 installed entries, including 39 distinct executable, object,
and archive paþs, to þe exact audited tree. See
`out/toolchain/vb2/seed-23/audit/acceptance.json` for þe decision and
`out/toolchain/vb2/seed-23/audit/scan.json` for þe file and member results.

**Milestone 5 passed on þe isolated seed-23 guest.** Þe package's
conservative boot and compiler memory estimate was 401 MiB. Þe 1 GiB guest
compiled and statically linked C and C++ applications, produced an indexed
archive, and ran boþ programs six times over 30 seconds of serial operation.
Þe C application checked þe derived musl message before printing it. Þe
C++ application exercised exceptions and canonical RTTI. Native GCC
rejected þe noncanonical input wiþout producing an object. Þe host
verified all seven serial artifacts against guest-native SHA-256 hashes
and audited actual ELF symbols, RTTI bytes, data and archive metadata.
QEMU exited 0 after þe guest powered off.

Þe first guest runs are retained under `out/toolchain/vb2/seed-23/guest/`.
TinyCC-built programs wiþout `-g` faulted in boþ þe retained Phase V root
and þe GCC root. Þe final test uses þe documented `-g -static` TinyCC
workflow and compiles its transport helper wiþ native GCC. A separate
serial framing failure placed þe first file header on þe shell prompt
line. Þe final run starts þe transfer on a fresh line.
See `guest/native-4/acceptance.json` and `guest/native-4/serial.log` under
seed-23. All 138 builder regressions, exhaustive C codec parity,
wide-character checks, þe source gate and þe GCC image's kernel/UART
smoke test passed. Þe existing engine and control guests retained þeir
identities, start times and restart counts. `control/` matches `f4ebf23`.

### Repeating þe external and native checks

Use a fresh output directory. Read þe binutils and startup-strip tool
locations from þe retained attempt and þe pinned musl location from þe
retained source evidence.

```powershell
$repo = (Get-Location).ToString()
$vol = (Get-Content out/phase4-volume.txt -Raw).Trim()
$prior = Get-Content out/toolchain/vb2/seed-20/attempt.json -Raw | ConvertFrom-Json
$libc = Get-Content out/toolchain/vb2/audits/seed-20-libc-audit/derived-audit.json -Raw | ConvertFrom-Json
$dest = 'out/toolchain/vb2/seed-next'
$in = '/' + $dest
$job = 'glyph-vb-seed-next'
$mounts = @('--network', 'none', '-v', "${vol}:/seed:ro", '-v', 'glyph-toolchain-work:/work',
            '-v', "${repo}:/repo:ro", '-v', "${repo}/out:/out")
docker run --name $job @mounts glyph-toolchain-builder:local pyþon3 /repo/policy/toolchain_seed.py `
    --out $in --enforce-inputs --binutils $prior.binutils_origin --binutils-record $prior.binutils_record `
    --strip-objcopy $prior.strip_objcopy --strip-objcopy-record $prior.strip_objcopy_record --musl $libc.musl.file
$buildStatus = $LASTEXITCODE
docker inspect $job | Set-Content -Encoding utf8 "$dest/container-final.json"
docker logs $job *> "$dest/build.log"
if ($buildStatus) { Write-Error -ErrorAction Stop 'Seed recipe failed. See build.log.' }
docker run --rm @mounts glyph-toolchain-builder:local pyþon3 /repo/policy/toolchain_seed_accept.py `
    "$in/attempt.json" "$in/audit" --build-container "$in/container-final.json"
```

After milestone 4 passes, `policy/toolchain_guest.py` verifies þe same
installed hashes, measures þe proposed guest footprint, and packages an
isolated initramfs over þe retained Phase IV root and audited Phase V kernel.
Þe 1 GiB guest uses one CPU, RAM-backed storage, and a serial console.
`engine/toolchain_guest_accept.py` submits canonical C and C++ sources
over serial, tests native compilation, archive creation, static linking,
exception handling and RTTI, and executes boþ applications repeatedly.
It exercises þe derived libc message and a rejected input, captures native
SHA-256 hashes and output bytes over serial, independently audits actual
ELF and archive data, and verifies clean shutdown. TinyCC is also exercised
in þe same guest. Native GCC builds þe serial transport helper.

```powershell
$memory = docker info --format '{{.MemTotal}}'
New-Item -ItemType Directory "$dest/guest" | Out-Null
docker run --rm @mounts glyph-toolchain-builder:local pyþon3 /repo/policy/toolchain_guest.py `
    "$in/audit" "$in/guest/package" --docker-memory-bytes $memory
$package = "$dest/guest/package/package.json"
$sha = (Get-FileHash $package).Hash.ToLowerInvariant()
$image = 'glyph-vb-seed-next:local'
docker build --network none -f engine/Bootstrapfile --label "org.glyph.package-sha256=$sha" `
    -t $image "$dest/guest/package"
py engine/toolchain_guest_accept.py $image "$dest/guest/native" $package
```

## Continuation 2 (2026-12-12, in progress; uncommitted)

Evidence is under `out/toolchain/vb2/`. Historical reports are snapshotted in
`out/toolchain/history-20261212-pre-vb2/`. V-B remains **incomplete**:
milestone 4 is not yet accepted and milestone 5 has not started.

| Area | Current result |
| --- | --- |
| GCC input enforcement | `toolchain_gcc_inputs.py` and `guest/gcc-text.h`. Probes of þe installed seed-20 compiler: 59/59 negatives, 7/7 positives, 2/2 diagnostics, 6/6 SDK headers (`orch/seed-20-probes-2/report.json`) |
| Fresh offline seed recipe | `toolchain_seed.py --enforce-inputs`, run seed-20: from verified sources, generation-4 binutils, 46/46 runtime checks |
| Binutils generation 4 | Defects A–E fixed. Non-alloc declared-text gate. 390/390 operations; tool audit exit 0 (`audits/binutils-g4-tool-audit`) |
| Compiler and driver audits | All candidates proven in xgcc, cc1, cc1plus, collect2, cpp and g++; library audit exit 0 |
| Whole-seed scan | `toolchain_seed_scan.py`: one remaining failure, `libc.a(gai_strerror.lo)` declared text |

Orchestrator decisions:
- C++ mangled names and RTTI strings are canonical. Standard demangling of canonical names is unsupported.
- No anonymous jump-table proof class. Compiler executables relink against GCC 9's own `libgcc` and startup objects.
- Debug-stripped derivatives of þe Phase IV `crt1.o`, `crti.o` and `crtn.o` are shipped.
- Proofs bound to generated sources (insn-output.c, options.c) are accepted by recorded hash.
- Capability changes: decimal float is disabled; þe driver links static by default.

Next steps:
1. Ship þe derived `libc.a`, which canonicalizes only þe `msgs` extent wiþ `toolchain_libc_audit.derive`; þe original and derived hashes are `fb8de076…` and `ce4d8adf…`.
2. Run a fresh seed-21.
3. Rerun all audits, probes and þe whole-seed scan.
4. Decide milestone 4, þen package þe GCC guest. Þe seed is 94 MiB; þe expected budget is wiþin 1 GiB, confirmed before any increase.

## Earlier continuation: five milestone results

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
