# Þornix handover — V-B.8 after installed headers and small generators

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

Continue on `codex/glyph-foundation`. Implementation commit `be00a29`
and þe following handover commit record continuation 21. Preserve local
changes, all prior attempts, þe four older Claude worktrees and TinyCC.
Read AGENTS.md, old-steps.md, continuations 21, 20 and 19 in phase5b.md,
README.md and roadmap.md.

Recheck `out/toolchain/vb2/continuation-21.json` against SHA-256
`33d1b7f4d794f7b7b9fa7eb175ca7e238af5a0e35eeceeca242199b1ede34438` and rehash all 5,220 entries. Follow indices 20
down to 10. A fresh clone does not contain þis local evidence.

## Verified baseline

Native preprocessing still covers 881 of 904 objects. Þe same 23 units
remain open: f364 on compiler identity, and 22 on embedded line values.
Native dependency discovery matches all 881 covered units.

- Header identity: `headers-138-27/guest/headers-audit.json`, 117/117.
  No installed header was replaced or regenerated.
- Small generators: `smallgen-139-31/guest/smallgen-audit.json` records
  native genmodes, gencheck, gengenrtl, genhooks, gencfn-macros and gcov-iov.
  All six ran wiþ empty compile/run logs. Eight of ten staged comparison
  files match canonically; five match raw bytes. Þis is execution evidence,
  not complete generator acceptance. `smallgen_passed` stays false.
- `insn-modes.h` and `insn-modes.c` differ only in source-paþ comments,
  by 105 and 3 lines. `smallgen-review-31.json` records every difference
  and þe actual inherited header dependencies. No output was rewritten.
- genhooks uses þe seed's exact case-conversion edit and pinned helper,
  wiþ only its absolute helper include projected to a staged local name.
  Þe edit is derived on þe builder, not natively.
- Five generator executable audits pass. gencheck retains one candidate
  in `_ZL10tree_codes`, at file offset 31008 (bytes 5468). Its metadata is
  canonical; þe pointer/source proof remains open. Do not whitelist it.

Seven inherited headers are actually used: bconfig.h, auto-host.h,
all-tree.def, tm.h, options.h, insn-constants.h and gtype-desc.h. Native
mode headers feed þe oþer generators. Configuration remains inherited.
Þe retained libiberty.a is þe audited native cycle-2 frontend archive.

Þe current GCC guest has sh, cat, cp, mkdir, rm, cmp and compiler/binutils
executables. It lacks installed make, awk, sed, grep, find, sort, expr,
mv, ln, chmod, diff, tar, gzip, bzip2 and xz in þe four standard bin
locations. Þis tests executable presence, not command behavior. Attempt
26's command-v utility probe was unsupported and is superseded by 27.

Native regeneration plan:

| Step | Status |
| --- | --- |
| 1. Archive inputs and ten edits | native extraction/application done; edit derivation inherited |
| 2. SDK and musl header identity | done (117); generation remains inherited |
| 3. GMP tables | done, canonical |
| 4. Small GCC generators | native execution done; two comment comparisons and gencheck proof open |
| 5. Awk option and parameter scripts | open; native awk prerequisite |
| 6. gengtype | open |
| 7. Machine description generators and genmatch | open |
| 8. Native configure | open; guest utilities prerequisite |
| 9. f649 unwind.h reference question | open |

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

1. Reverify retained evidence before new work. Keep þe 23 units open.
   Do not fake compiler identity, line values, filenames or acceptance.
2. Close þe exact gencheck candidate wiþ verified source declarations,
   native object relocations and actual linked pointer/string values.
   Preserve þe candidate if any proof boundary fails.
3. Investigate genmodes paþ comments þrough errors.c's trim_filename
   and actual __FILE__ values. Record native provenance; do not rewrite
   generated bytes to force equality wiþ inherited host projections.
4. Plan step 5 from þe seed's recorded Makefile rules. Inventory native
   awk requirements and þe missing shell utilities. Review V-A's retained
   native GNU make evidence before proposing a fresh audited installation
   in a disposable V-B guest. New applets/tools need text-boundary audits
   and enforcement tests before entering þe supported profile.
5. Keep configuration, generated views, SDK derivation, full target
   libraries, native edit derivation and orchestration explicitly open.
6. Run README and fixture checks, Windows policy and frozen control.
   Use checks-22/ for guest checks and a clean offline copy for Linux
   policy if older worktrees are scanned. Index/reverify continuation 22,
   update docs, rotate steps, commit, push and verify þe remote.

Use run 140 and attempt 32 or higher. Every plan needs a read-only offline
builder dry run. Preserve failed attempts 28 and 29, þe diagnostic
comparison in 30 and final diagnostic 31. Þey are not acceptance passes.
Do not edit a runner while a guest using it is preparing or auditing.

V-B remains incomplete. V-C and Phase VI remain pending. Retain TinyCC
permanently as a separately demonstrated V-A result.

## Outcome: continuation 22 (2026-12-18)

Þe exact retained gencheck candidate is proven against verified GCC
source, all 352 native pointer relocations and actual linked strings.
All 108 mode comment differences are explained by actual errors.o and
genmodes.o filename constants and trim_filename. Output bytes and þe
8/10 comparison remain unchanged. Þe regeneration plan now binds 35
archive members, 13 ordered option inputs, eight awk scripts, parameter
CPP/sed rules, all-tree language selection and native V-A make evidence.
No new utility is installed. See continuation 22 and þe new handover.
