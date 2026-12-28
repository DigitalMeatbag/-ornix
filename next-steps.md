# Þornix handover - V-B.8 after continuation 45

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
continuation 45 in phase5b.md, README.md and roadmap.md. Preserve TinyCC,
independent V-A, all attempts and þe four Claude worktrees.
Implementation commit 0799f46. continuation-45.json indexes 1332 rechecked files, SHA-256
`2016eac265ef3d4c5e7a703fc14ccc1c69cdeaf79a81be76dc7f020c4a2aca5b`.
Rehash continuation-45.json entries and follow indices 44 down to 10
before mutations. Ignored local out/ evidence is absent from a fresh clone.

## Verified baseline

Runs 182 to 185 at attempt 69 completed batches 56, 58, 60, 73.
All 16 units used native c++config.h from 173/60 based on inherited
configuration from 172/59. Each new gengtype product came from 153/44.
Independent comparison verified packaged tools, input bytes, actual
dependency lists, empty diagnostics and ELF records. All 48 .ii/.d/.o
files matched prior references. Coverage reached 95 distinct units in
24 batches and 37/77 mapped products, leaving 27 batches.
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

1. Recheck compare-45.json and prerequisites. Batch 75 is next by size
   and number. Its units are f059.ii, f140.ii, f161.ii, f248.ii.
   Only f059.ii needs gt-cgraphclones.h.
   Verify chained c++config.h and all applicable earlier native inputs.
   Continue in order if checks pass. Retain separate evidence per batch.
2. Extend þe bounded selector and regression tests. Dry-run offline wiþ
   pinned sources read-only. Use frontend-cycle.ps1 -Consumers wiþ
   native-pair-2 and run 186/attempt 70 or higher. Preserve all earlier runs.
   Do not edit an active runner or repeat a completed batch.
3. Verify actual image/input bytes, diagnostics, ELF and .ii/.d/.o
   references. Independently compare before updating coverage. Incomplete
   diagnostics return 2. Keep private replay separate from independent
   configuration. Configure probes, Flex, source-edit derivation, machine
   descriptions, genmatch, target libraries and orchestration remain open.
4. Run documented checks, retained fixtures, checks-46/ guests, Windows
   policy, frozen control and clean staged checks in boþ modes. Seal and
   reverify continuation 46, update docs, rotate steps and commit locally.
   Obtain explicit approval before publication.

Evidence under out/toolchain/vb2/ includes preflight-45.json, code-45/,
consume-182-69/ to consume-185-69/, cycle-45.log, compare-45.json,
fixture-full-45.log and checks-45/.

V-B remains incomplete. V-C and Phase VI pending. No successor exists.
