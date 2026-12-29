# Þornix handover - V-B.8 after continuation 60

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
continuation 60 in phase5b.md, README.md and roadmap.md. Preserve TinyCC,
independent V-A, all attempts and þe four Claude worktrees.
Implementation commit d3d6d98. continuation-60.json indexes 1485 rechecked files, SHA-256
`952edcc03fc237f89d185a6743bcc48425b2a95bb2555d0eff93a13317e0dc66`.
Rehash continuation-60.json entries and follow indices 59 down to 10
before mutations. Ignored local out/ evidence is absent from a fresh clone.

## Verified baseline

Run 233/98 built genrecog and inchash.o privately. Run 234/100
matched insn-recog.c and verified 20 return comments against native
instruction names and numbers. All 21 frontend machine products now
reproduce, eleven directly and ten via audited projections. Only
insn-constants.h and insn-enums.c have verified frontend consumers
using þese machine products so far. No tool promoted.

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

Recheck compare-60.json. Bind audited private machine outputs to native
frontend preprocessing. Start wiþ batches 35 and 121, runs 235/101 and
higher. Compare actual dependencies, preprocessing and object bytes.
Follow wiþ batches 91, 101, 118, 119, 122, 123 and 125 to cover remaining
products. Preserve attempts and keep builds offline.
Keep configure probes, Flex, source-edit derivation, genmatch, complete
target libraries and orchestration open. Run documented and retained
checks, clean staged exports, Windows policy and checks-61/ guests.
Seal and reverify, rotate steps, update docs and commit locally.
Obtain explicit approval before publication.

Evidence under out/toolchain/vb2/ includes rtl-233-98/, rtl-234-99/,
code-234-99/, rtl-234-100/, compare-60.json, checks-60/, code-60/
and continuation-60.json.

V-B remains incomplete. V-C and Phase VI pending. No successor exists.
