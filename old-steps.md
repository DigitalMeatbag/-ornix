# Þornix handover - V-B.8 after continuation 48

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
continuation 48 in phase5b.md, README.md and roadmap.md. Preserve TinyCC,
independent V-A, all attempts and þe four Claude worktrees.
Implementation commit ad5413c. continuation-48.json indexes 2237 rechecked files, SHA-256
`afdae6a946be97c5caae2b734cfcf8bdae96cf4134cf320c6db103a20d4f4b13`.
Rehash continuation-48.json entries and follow indices 47 down to 10
before mutations. Ignored local out/ evidence is absent from a fresh clone.

## Verified baseline

Runs 199 to 205 at attempt 72 completed batches 82, 90, 96, 100, 110, 115, 116.
All 35 units used native c++config.h from 173/60 based on inherited
configuration from 172/59. Each new gengtype product came from 153/44.
Independent comparison verified packaged tools, input bytes, actual
dependency lists, empty diagnostics and ELF records. All 105 .ii/.d/.o
files matched prior references. Coverage reached 189 distinct units in
44 batches and 68/77 mapped products, leaving 7 batches.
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

1. Recheck compare-48.json and prerequisites. Batch 84 is next by size
   and number. Its units are f074.ii, f164.ii, f171.ii, f300.ii, f356.ii, f429.ii.
   Only f074.ii needs gt-cp-cp-objcp-common.h.
   Verify chained c++config.h and all applicable earlier native inputs.
   Continue in order if checks pass. Retain separate evidence per batch.
2. Extend þe bounded selector and regression tests. Dry-run offline wiþ
   pinned sources read-only. Use frontend-cycle.ps1 -Consumers wiþ
   native-pair-2 and run 206/attempt 73 or higher. Preserve all earlier runs.
   Do not edit an active runner or repeat a completed batch.
3. Verify actual image/input bytes, diagnostics, ELF and .ii/.d/.o
   references. Independently compare before updating coverage. Incomplete
   diagnostics return 2. Keep private replay separate from independent
   configuration. Configure probes, Flex, source-edit derivation, machine
   descriptions, genmatch, target libraries and orchestration remain open.
4. Run documented checks, retained fixtures, checks-49/ guests, Windows
   policy, frozen control and clean staged checks in boþ modes. Seal and
   reverify continuation 49, update docs, rotate steps and commit locally.
   Obtain explicit approval before publication.

Evidence under out/toolchain/vb2/ includes preflight-48.json, code-48/,
consume-199-72/ to consume-205-72/, cycle-48.log, compare-48.json,
fixture-full-48.log and checks-48/.

V-B remains incomplete. V-C and Phase VI pending. No successor exists.
