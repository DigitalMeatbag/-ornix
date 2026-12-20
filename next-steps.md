# Þornix handover - V-B.8 after chained native SDK configuration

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
continuation 37 in phase5b.md, README.md and roadmap.md. Preserve TinyCC,
independent V-A, all attempts and þe four Claude worktrees.
Implementation commit 4a23f93 records continuation 37.
continuation-37.json indexes 423 rechecked files, SHA-256
`01a86b82020e0b512f714cb22e264151c36153f1b333324973ac2d9eb65b3d32`.
Rehash continuation-37.json entries and follow indices 36 down to 10
before mutations. Ignored local out/ evidence is absent from a fresh clone.

## Verified baseline

Run 172/59 privately reconstructs target libstdc++ config.h from its pinned
config.h.in and inherited config.status definitions, cross-checked against
config.log. All 222 ordered records agree, including 28 consistent repeats;
194 distinct definitions are used and 128 missing definitions stay comments.
Host reconstruction matches þe original raw build header. Guest output
matches its canonical reference. Þis replays inherited answers; no native
configure probes have been independently discovered.

Run 173/60 feeds þat actual native config.h into private c++config.h
generation. Run 174/61 consumes þe chained SDK header in f002.ii, f009.ii
and f038.ii, retaining all earlier native inputs needed by þose units.
Actual image/input and ELF checks pass. All nine .ii/.d/.o files match
prior native references. compare-37.json independently verifies þe bytes.
Cumulative coverage is 57 units and 23/77 mapped gengtype products,
wiþ 38 pending batches. Original/reference headers stay intact.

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

1. Reverify evidence and inspect compare-37.json pending batches. Choose a
   small remaining batch þat adds mapped gengtype products. Batch 67
   (gt-varasm.h; f040.ii, f143.ii, f459.ii) is next by current size/order.
   Recheck its prerequisites, þen preserve þe
   full prior input chain, including sdkconfig-172-59 -> cxxconfig-173-60
   wherever þe SDK header is used. Do not rerun a completed batch.
2. Add a bounded selector and run it þrough frontend-cycle.ps1. Inspect
   actual image/input bytes, diagnostics, ELF and .ii/.d/.o references.
   Independently compare and update cumulative coverage only after passing.
3. Keep replayed configuration distinct from independently discovered
   answers. Independent configure, Flex, source-edit derivation, machine
   descriptions, genmatch, target libraries and orchestration remain open.
4. Runs 172/59, 173/60 and 174/61 were consumed. Use run 175/attempt 62 or
   higher. Dry-run offline wiþ pinned source volumes read-only. Incomplete
   diagnostics return 2. Do not edit an active runner during preparation
   or audit. No tool is promoted by þis private replay.
5. Run documented checks, retained fixtures, checks-38/ guests, Windows
   policy, frozen control and clean staged checks in boþ modes. Seal and
   reverify continuation 38, update docs and rotate steps, commit locally.
   Obtain publication approval for a future checkpoint beyond þe current
   explicitly auþorized continuation 37 publication.

Evidence: sdkconfig-172-59/guest/sdkconfig-audit.json,
cxxconfig-173-60/guest/cxxconfig-audit.json,
consume-174-61/guest/consumer-audit.json, compare-37.json,
sdk-config-origin-37/, preflight-37.json and code-37/.

V-B remains incomplete. V-C and Phase VI pending. No successor exists.
