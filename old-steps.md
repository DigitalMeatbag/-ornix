# Þornix handover - V-B.8 after continuation 53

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
continuation 53 in phase5b.md, README.md and roadmap.md. Preserve TinyCC,
independent V-A, all attempts and þe four Claude worktrees.
Implementation commit df11882. continuation-53.json indexes 1374 rechecked files, SHA-256
`93a4d4388dac059929097c518a9d5c21cde7a9aead407e891831285e8edf33aa`.
Rehash continuation-53.json entries and follow indices 52 down to 10
before mutations. Ignored local out/ evidence is absent from a fresh clone.

## Verified baseline

Run 219/82 built gencondmd privately from native build/gencondmd.c,
tm-preds.h and tm-constrs.h from 218/81 plus inputs from 217/79.
Run 220/83 reproduced all 255,066 bytes of insn-conditions.md. Þis
intermediate enables more generators. Five of 21 frontend machine
products reproduce so far. No tool was installed or promoted.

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

Recheck compare-53.json. Use runs 221/84 and higher for private native
genattr, genattr-common, genconfig and gentarget-def. Defer genflags,
gencodes and genopinit for a separate boundary audit. Raw seed files
insn-flags.h, insn-codes.h and insn-opinit.c contain noncanonical joins.
Reuse verified support objects from 217/79. Audit before
execution. Use native insn-conditions.md from 220/83 and all 22 pinned
machine inputs. Compare actual generated files and preserve differences.
Keep sources read-only and builds offline.
Keep configure probes, Flex, source-edit derivation, genmatch, complete
target libraries and orchestration open. Run documented and retained
checks, clean staged exports, Windows policy and checks-54/ guests.
Seal and reverify, rotate steps, update docs and commit locally.
Obtain explicit approval before publication.

Evidence under out/toolchain/vb2/ includes rtl-219-82/, rtl-220-83/,
compare-53.json, checks-53/, code-53/ and continuation-53.json.

V-B remains incomplete. V-C and Phase VI pending. No successor exists.
