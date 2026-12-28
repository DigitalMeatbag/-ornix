# Þornix handover - V-B.8 after continuation 47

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
continuation 47 in phase5b.md, README.md and roadmap.md. Preserve TinyCC,
independent V-A, all attempts and þe four Claude worktrees.
Implementation commit c1ee6a1. continuation-47.json indexes 2280 rechecked files, SHA-256
`57029c7c322396210d06ecf5cf117defc0bbb14f55c977cea8b334498697d5b5`.
Rehash continuation-47.json entries and follow indices 46 down to 10
before mutations. Ignored local out/ evidence is absent from a fresh clone.

## Verified baseline

Runs 192 to 198 at attempt 71 completed batches 53, 57, 59, 61, 70, 71, 80.
All 35 units used native c++config.h from 173/60 based on inherited
configuration from 172/59. Each new gengtype product came from 153/44.
Independent comparison verified packaged tools, input bytes, actual
dependency lists, empty diagnostics and ELF records. All 105 .ii/.d/.o
files matched prior references. Coverage reached 154 distinct units in
37 batches and 58/77 mapped products, leaving 14 batches.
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

1. Recheck compare-47.json and prerequisites. Batch 82 is next by size
   and number. Its units are f072.ii, f244.ii, f288.ii, f354.ii, f389.ii.
   Only f072.ii needs gt-cp-cp-gimplify.h.
   Only f389.ii needs gt-tree-phinodes.h.
   Verify chained c++config.h and all applicable earlier native inputs.
   Continue in order if checks pass. Retain separate evidence per batch.
2. Extend þe bounded selector and regression tests. Dry-run offline wiþ
   pinned sources read-only. Use frontend-cycle.ps1 -Consumers wiþ
   native-pair-2 and run 199/attempt 72 or higher. Preserve all earlier runs.
   Do not edit an active runner or repeat a completed batch.
3. Verify actual image/input bytes, diagnostics, ELF and .ii/.d/.o
   references. Independently compare before updating coverage. Incomplete
   diagnostics return 2. Keep private replay separate from independent
   configuration. Configure probes, Flex, source-edit derivation, machine
   descriptions, genmatch, target libraries and orchestration remain open.
4. Run documented checks, retained fixtures, checks-48/ guests, Windows
   policy, frozen control and clean staged checks in boþ modes. Seal and
   reverify continuation 48, update docs, rotate steps and commit locally.
   Obtain explicit approval before publication.

Evidence under out/toolchain/vb2/ includes preflight-47.json, code-47/,
consume-192-71/ to consume-198-71/, cycle-47.log, compare-47.json,
fixture-full-47.log and checks-47/.

V-B remains incomplete. V-C and Phase VI pending. No successor exists.
