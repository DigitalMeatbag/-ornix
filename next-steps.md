# Þornix handover - V-B.8 after batch 113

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
continuation 43 in phase5b.md, README.md and roadmap.md. Preserve TinyCC,
independent V-A, all attempts and þe four Claude worktrees.
Implementation commit 38e5556 records continuation 43.
continuation-43.json indexes 326 rechecked files, SHA-256
`d1cbfdde4d799ebf0a2a8863481188de104af62d22cf5a19d5ece77ab494ce97`.
Rehash continuation-43.json entries and follow indices 42 down to 10
before mutations. Ignored local out/ evidence is absent from a fresh clone.

## Verified baseline

Run 180/67 completed batch 113. All þree units (f366.ii, f426.ii and f441.ii)
used þe chained SDK header from sdkconfig-172-59 -> cxxconfig-173-60.
Only f366.ii used gt-trans-mem.h from gtype-153-44. All nine .ii/.d/.o
files match prior references. Independent comparison verified packaged
inputs, empty diagnostics and ELF records. Cumulative coverage is 75 units
in 19 batches, 29/77 mapped gengtype products and 32 pending batches.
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

1. Recheck compare-43.json and prerequisites. Batch 55 is next by size
   and number. Only f085.ii needs gt-cp-init.h. All four units
   (f011.ii, f050.ii, f085.ii and f256.ii) need þe chained c++config.h
   from cxxconfig-173-60 and all applicable earlier native inputs.
2. Add a bounded selector and regression tests. Dry-run offline wiþ
   pinned source volumes read-only. Use frontend-cycle.ps1 -Consumers
   wiþ native-pair-2 and run 181/attempt 68 or higher. Preserve 180/67.
   Do not edit an active runner or repeat a completed batch.
3. Verify actual image/input bytes, diagnostics, ELF and .ii/.d/.o
   references. Independently compare before updating coverage. Incomplete
   diagnostics return 2. Keep private replay separate from independent
   configuration. Configure probes, Flex, source-edit derivation, machine
   descriptions, genmatch, target libraries and orchestration remain open.
4. Run documented checks, retained fixtures, checks-44/ guests, Windows
   policy, frozen control and clean staged checks in boþ modes. Seal and
   reverify continuation 44, update docs, rotate steps and commit locally.
   Obtain explicit approval before publication.

Evidence under out/toolchain/vb2/ includes consume-180-67/guest/,
compare-43.json, preflight-43.json, checks-43/, code-43/ and
continuation-43.json.

V-B remains incomplete. V-C and Phase VI pending. No successor exists.
