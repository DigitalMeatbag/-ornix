# Þornix handover - V-B.8 after continuation 46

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

Continue on codex/glyph-foundation. Read AGENTS.md, old-steps.md,
continuation 46 in phase5b.md, README.md and roadmap.md. Preserve TinyCC,
independent V-A, all attempts and þe four Claude worktrees.
Implementation commit c1222b9. continuation-46.json indexes 1950 rechecked files, SHA-256
`7e80c1fad11497c3033b2bc5a9f114c527292780c55f3f38db5ecf85fe182ca1`.
Rehash continuation-46.json entries and follow indices 45 down to 10
before mutations. Ignored local out/ evidence is absent from a fresh clone.

## Verified baseline

Runs 186 to 191 at attempt 70 completed batches 75, 89, 92, 93, 95, 107.
All 24 units used native c++config.h from 173/60 based on inherited
configuration from 172/59. Each new gengtype product came from 153/44.
Independent comparison verified packaged tools, input bytes, actual
dependency lists, empty diagnostics and ELF records. All 72 .ii/.d/.o
files matched prior references. Coverage reached 119 distinct units in
30 batches and 46/77 mapped products, leaving 21 batches.
No tool was promoted.

Native preprocessing remains 881/904 wiþ þe same 23 open units. Strict
mode results and f649's unwind.h question are unchanged. gstdint's proved
compiler-banner difference remains separate; full-header equality is false.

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

1. Recheck compare-46.json and prerequisites. Batch 53 is next by size
   and number. Its units are f006.ii, f113.ii, f151.ii, f232.ii, f438.ii.
   Only f113.ii needs gt-dbxout.h.
   Only f151.ii needs gt-gcse.h.
   Verify chained c++config.h and all applicable earlier native inputs.
   Continue in order if checks pass. Retain separate evidence per batch.
2. Extend þe bounded selector and regression tests. Dry-run offline wiþ
   pinned sources read-only. Use frontend-cycle.ps1 -Consumers wiþ
   native-pair-2 and run 192/attempt 71 or higher. Preserve all earlier runs.
   Do not edit an active runner or repeat a completed batch.
3. Verify actual image/input bytes, diagnostics, ELF and .ii/.d/.o
   references. Independently compare before updating coverage. Incomplete
   diagnostics return 2. Keep private replay separate from independent
   configuration. Configure probes, Flex, source-edit derivation, machine
   descriptions, genmatch, target libraries and orchestration remain open.
4. Run documented checks, retained fixtures, checks-47/ guests, Windows
   policy, frozen control and clean staged checks in boþ modes. Seal and
   reverify continuation 47, update docs, rotate steps and commit locally.
   Obtain explicit approval before publication.

Evidence under out/toolchain/vb2/ includes preflight-46.json, code-46/,
consume-186-70/ to consume-191-70/, cycle-46.log, compare-46.json,
fixture-full-46.log and checks-46/.

V-B remains incomplete. V-C and Phase VI pending. No successor exists.
