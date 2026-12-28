# Þornix handover - V-B.8 after continuation 56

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
continuation 56 in phase5b.md, README.md and roadmap.md. Preserve TinyCC,
independent V-A, all attempts and þe four Claude worktrees.
Implementation commit 29919c5. continuation-56.json indexes 1426 rechecked files, SHA-256
`8ed892889dc03ef44bd556fd85c95acfadd80449df83d611bfedb385f28dbc88`.
Rehash continuation-56.json entries and follow indices 55 down to 10
before mutations. Ignored local out/ evidence is absent from a fresh clone.

## Verified baseline

Run 225/90 built genemit and genextract privately. Run 226/91 reproduced
insn-emit.c and insn-extract.c exactly as raw seed files. Verified
21 projected identifier occurrences and 17 projected instruction names
in comments, respectively. Ten frontend machine products reproduce
directly and five more via projection. Six remain. No tool promoted.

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

Recheck compare-56.json. Use runs 227/92 and higher for private
genattrtab. Audit ELF before execution. Check insn-attrtab.c,
insn-dfatab.c and insn-latencytab.c against pinned references. Require
all projected changes to be instruction-name comments. Verify collisions,
preserve attempts and keep sources read-only and builds offline.
Keep configure probes, Flex, source-edit derivation, genmatch, complete
target libraries and orchestration open. Run documented and retained
checks, clean staged exports, Windows policy and checks-57/ guests.
Seal and reverify, rotate steps, update docs and commit locally.
Obtain explicit approval before publication.

Evidence under out/toolchain/vb2/ includes code-225-89/, rtl-225-90/,
rtl-226-91/, compare-56.json, checks-56/, code-56/ and continuation-56.json.

V-B remains incomplete. V-C and Phase VI pending. No successor exists.
