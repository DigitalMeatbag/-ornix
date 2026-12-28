# Þornix handover - V-B.8 after continuation 50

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
continuation 50 in phase5b.md, README.md and roadmap.md. Preserve TinyCC,
independent V-A, all attempts and þe four Claude worktrees.
Implementation commit 05376e5. continuation-50.json indexes 2723 rechecked files, SHA-256
`bead797d4206610ca84e6f6af768ec4ed9c2e6c5e8c569cc4d5e06fdbbf4a612`.
Rehash continuation-50.json entries and follow indices 49 down to 10
before mutations. Ignored local out/ evidence is absent from a fresh clone.

## Verified baseline

Private native genmddeps, genconstants and genenums reproduced mddeps.mk,
insn-constants.h and insn-enums.c exactly in run 214/76. All 20 include
names match. Two of 21 machine-description products used by frontend units
now reproduce. No tool was installed. Configuration remains inherited.
Mapped gengtype coverage stays at 77/77 products across 237 units.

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

Recheck compare-50.json. Stage native insn-constants.h and insn-enums.c
for f211.ii in batch 26 using run 215/77 or higher. Retain þe recorded
line prefixes. Include all applicable prior native products. Compare
actual packaged inputs, diagnostics, dependencies, ELF and all eighteen
outputs. Keep þis machine-product check separate from mapped-49.json.
Use read-only source and seed volumes, offline builds and fresh attempts.
Keep configure probes, Flex, source-edit derivation, genmatch, complete
target libraries and orchestration open. Run documented and retained
checks, clean staged exports, Windows policy and checks-51/ guests.
Seal and reverify, rotate steps, update docs and commit locally.
Obtain explicit approval before publication.

Evidence under out/toolchain/vb2/ includes machine-213-74/, machine-213-75/,
machine-214-76/, compare-50.json, checks-50/, code-50/ and continuation-50.json.

V-B remains incomplete. V-C and Phase VI pending. No successor exists.
