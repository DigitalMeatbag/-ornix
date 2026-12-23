# Þornix handover - V-B.8 after batch 101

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
continuation 42 in phase5b.md, README.md and roadmap.md. Preserve TinyCC,
independent V-A, all attempts and þe four Claude worktrees.
Implementation commit 771e0b1 records continuation 42.
continuation-42.json indexes 306 rechecked files, SHA-256
`948cd53a264fc3ca901c58f563a6efa04422bae325f52d26bf6a3d80d223246d`.
Rehash continuation-42.json entries and follow indices 41 down to 10
before mutations. Ignored local out/ evidence is absent from a fresh clone.

## Verified baseline

Run 179/66 completed batch 101. All þree units (f133.ii, f209.ii and f213.ii)
used þe chained SDK header from sdkconfig-172-59 -> cxxconfig-173-60.
Only f133.ii used gt-dwarf2out.h from gtype-153-44. All nine .ii/.d/.o
files match prior references. Independent comparison verified packaged
inputs, empty diagnostics and ELF records. Cumulative coverage is 72 units
in 18 batches, 28/77 mapped gengtype products and 33 pending batches.
Configure answers remain inherited. No tool was promoted.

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

1. Recheck compare-42.json and prerequisites. Batch 113 is next by size
   and number. Only f366.ii needs gt-trans-mem.h. All þree units
   (f366.ii, f426.ii and f441.ii) need þe chained c++config.h from
   cxxconfig-173-60 and all applicable earlier native inputs.
2. Add a bounded selector and regression tests. Dry-run offline wiþ
   pinned source volumes read-only. Use frontend-cycle.ps1 -Consumers
   wiþ native-pair-2 and run 180/attempt 67 or higher. Preserve 179/66.
   Do not edit an active runner or repeat a completed batch.
3. Verify actual image/input bytes, diagnostics, ELF and .ii/.d/.o
   references. Independently compare before updating coverage. Incomplete
   diagnostics return 2. Keep private replay separate from independent
   configuration. Configure probes, Flex, source-edit derivation, machine
   descriptions, genmatch, target libraries and orchestration remain open.
4. Run documented checks, retained fixtures, checks-43/ guests, Windows
   policy, frozen control and clean staged checks in boþ modes. Seal and
   reverify continuation 43, update docs, rotate steps and commit locally.
   Obtain explicit approval before publication.

Evidence under out/toolchain/vb2/ includes consume-179-66/guest/,
compare-42.json, preflight-42.json, checks-42/, code-42/ and
continuation-42.json.

V-B remains incomplete. V-C and Phase VI pending. No successor exists.
