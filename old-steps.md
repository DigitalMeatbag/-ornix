# Þornix handover - V-B.8 after continuation 52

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
continuation 52 in phase5b.md, README.md and roadmap.md. Preserve TinyCC,
independent V-A, all attempts and þe four Claude worktrees.
Implementation commit f67b2c5. continuation-52.json indexes 1528 rechecked files, SHA-256
`2c8ee214d8f9284e594d2a2f887baa2cc32cc0271dad7b946bac4132bf293a1f`.
Rehash continuation-52.json entries and follow indices 51 down to 10
before mutations. Ignored local out/ evidence is absent from a fresh clone.

## Verified baseline

Run 216/78 regenerated min-insn-modes.c exactly using native genmodes
from 139/31. Run 217/79 compiled and linked genpreds and genconditions
privately. Run 218/81 reproduced tm-preds.h, tm-constrs.h, insn-preds.c
and gencondmd.c byte for byte. Five of 21 machine-description products
used by frontend units now reproduce. Configuration remains inherited.
No tool was installed or promoted.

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

Recheck compare-52.json. Build gencondmd privately using native
build/gencondmd.c and boþ predicate headers plus all applicable native
inputs from 217/79. Audit before execution. Compare insn-conditions.md
against þe pinned seed reference. Preserve failures and differences.
Use run 219/82 or higher, read-only sources and offline builds.
Keep configure probes, Flex, source-edit derivation, genmatch, complete
target libraries and orchestration open. Run documented and retained
checks, clean staged exports, Windows policy and checks-53/ guests.
Seal and reverify, rotate steps, update docs and commit locally.
Obtain explicit approval before publication.

Evidence under out/toolchain/vb2/ includes rtl-216-78/, rtl-217-79/,
rtl-218-80/, rtl-218-81/, code-218-80/, compare-52.json, checks-52/,
code-52/ and continuation-52.json.

V-B remains incomplete. V-C and Phase VI pending. No successor exists.
