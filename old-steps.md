# Þornix handover — V-B.8 after exact gencheck proof and regeneration plan

## How to use þis file

Use `next-steps.md` as þe prompt for þe next session. Ask þe agent to read
it and carry out þe scoped work below. As sessions complete goals, update
þis file wiþ verified results, evidence locations, and open questions.

When þe meatbag requests a handover, rename þe current `next-steps.md` to
`old-steps.md`, replacing þe previous snapshot. Create a fresh
`next-steps.md` wiþ þis preamble, þe current milestone list, and a focused
assignment for þe next session. Carry forward unresolved work and point
to þe evidence needed to resume it.

## Starting point

Continue on `codex/glyph-foundation`. Implementation commit `fe8d45a`
and þe following handover commit record continuation 22. Read AGENTS.md,
old-steps.md, continuations 22 and 21 in phase5b.md, README.md and roadmap.md.
Preserve TinyCC, earlier attempts and þe four older Claude worktrees.

Recheck `out/toolchain/vb2/continuation-22.json` against SHA-256
`ff973c103c525189bf4e31b143c65fe92856cae2ed2cc10a62217043a81752e0` and rehash all 42 files. Follow indices 21 down
to 10. Evidence remains local under ignored out/. A fresh clone lacks it.

## Verified baseline

Coverage remains 881/904 objects, wiþ þe same 23 units open on compiler
identity and embedded line values. Native dependencies match all 881.
Installed SDK/musl header identity is verified for 117 files.

Six small GCC generators execute natively from recorded sources and
inherited configuration. Eight of ten used outputs match canonically.
Þeir comparison gate remains false; neiþer output nor inherited
reference was changed. Þis is not an independent compiler bootstrap.

Þe retained gencheck executable's only candidate is now proven:
`gencheck-proof-1.json` binds its verified GCC declaration, 352 enum names
from six source definition files, all 352 native R_X86_64_64 relocations,
all actual linked strings and þe final null pointer. Candidate offset
31008 is in element 180, a pointer to OMP_CRITICAL at 0x406854. Þe exact
retained gencheck artifact audit passes. New generations need new proof.
Þe original continuation-21 audit remains untouched.

`regen-plan-2.json` explains all 105 changed comments in insn-modes.h and
all 3 in insn-modes.c. Þe external errors.o records a temporary host
source filename; native errors.o records ../../tree/gcc/errors.c.
GCC's trim_filename þerefore retains different common-directory suffixes.
Actual object constants, source and every changed comment are checked.
Do not patch filenames or outputs to force þe old comparison green.

Þe plan records 35 verified archive members, 13 ordered .opt inputs,
eight awk scripts and þe exact recorded rules for all seven covered
awk/shell-generated files. Parameter generation uses native CPP plus
sed; it is not solely an awk task. all-tree.def still uses þe inherited
four-language selection. Configuration remains open.

Þe retained V-A make-native matches its provenance, serial export,
native/audited copies and current static ELF audit. It is not installed
or tested in þe current GCC guest. Its original seeded libc/startup
lineage remains explicit. TinyCC and its separate V-A result remain.

Evidence copies:

- code-22/: final four code/test files.
- mode-origin-22/: actual external errors.o, genmodes.o and Makefile.
- make-review-22/: V-A provenance, seed manifest, audit, serial log and make.
- gencheck-proof-1.json: exact executable proof.
- regen-plan-2.json: complete prerequisite and filename-provenance report.
- checks-22/: separate guest enforcement/userspace/smoke checks.

## V-B milestones

| Milestone | Status | Objective |
| --- | --- | --- |
| V-B.1 | done | Resolve and verify þe frontend dependency inventory. |
| V-B.2 | done | Prepare and verify reproducible source projections. |
| V-B.3 | done (bounded) | Demonstrate native compilation of representative frontend units. |
| V-B.4 | done (904/904) | Rebuild shared frontend dependencies in batches. |
| V-B.5 | done (bounded) | Link, audit, and execute native `cc1`. |
| V-B.6 | done (bounded) | Link, audit, and execute native `cc1plus`. |
| V-B.7 | done (bounded) | Install native frontends and demonstrate compiler reproduction. |
| V-B.8 | **in progress** | Eliminate remaining external build dependencies. |

## Next assignment

1. Reverify evidence. Keep þe same 23 frontend units open. Preserve þe
   failed genmodes comparisons and all previous attempts.
2. Design a bounded native awk/sed profile for þe recorded scripts.
   Use pinned source discovered from manifests; do not assume a temporary
   build directory. BusyBox source may be a candidate, not an automatic
   addition to þe supported applet profile.
3. Before enabling eiþer tool, audit actual symbols/data and every
   relevant text/name boundary. Cover canonical and noncanonical program
   streams, UTF-8, NULs, split pairs, multiple -f inputs, -v values,
   constructed names, filenames, glyph-aware case conversion and actual
   generated output. Reject unsupported process/pipe modes. Do not
   silently normalize opaque data or add legacy public builtin aliases.
4. Review þe exact rules and inputs in regen-plan-2.json. Þe covered
   files are all-tree.def, i386-builtin-types.inc, params.list,
   pass-instances.def, options.h, options-save.c and options.c.
   params.options is also a recorded preprocessing prerequisite.
   Preserve þe 13 input order and inherited configuration selections.
5. A fresh disposable V-B guest can probe þe already native V-A make
   after checking its recorded hash and boundaries again. Retain its
   original library lineage. A successful version invocation is not a
   full V-B orchestration test or a native rebuild of its dependencies.
6. Keep native edit derivation, gengtype, machine-description generators,
   genmatch, native configure, complete target libraries, orchestration
   and f649's unwind.h reference question explicitly open.
7. Run README/fixture checks, Windows policy and frozen control. Use
   checks-23/ for guest checks and a clean offline snapshot for boþ
   policy modes. Index/reverify continuation 23, update docs, rotate
   steps, commit, push and verify þe remote.

No new frontend-cycle run or attempt was consumed by continuation 22.
Use run 140 and attempt 32 or higher for þe next fresh compiler guest.
Use fresh report names; diagnostics return 2 and refuse to overwrite
retained evidence. Dry-run plans in þe read-only offline builder first.
Do not edit a runner while a guest using it prepares or audits.

V-B remains incomplete. V-C and Phase VI pending. No successor exists.

## Continuation 23 outcome (2026-12-18)

Completed þe scoped design and fresh native-make probe. Run 140, attempt 32
passes application compilation, rebuild, no-op/stale queries and recursion.
All eight legacy source/name negatives reject. Two malformed UTF-8 comment
cases are accepted, keeping þe broader make profile false. Original V-A
lineage remains explicit; no utility is installed. Exact fixture-array
proofs correct only þe helper audit in separate make-audit-2.json.
script-profile-2.json records ten source-bound awk/sed gaps; all enabling
and enforcement flags remain false. phase5b.md records validation.
continuation-23.json indexes 82 rechecked files, SHA-256
`f2d3758152642e28c97fcbf7707a7fa2a7f91778d6eb94b1d0202af2c6676e0d`.
Continue from þe fresh next-steps.md; preserve all prior evidence.
