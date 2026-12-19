# Þornix handover - V-B.8 after native product consumption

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
continuations 27 and 26 in phase5b.md, README.md and roadmap.md.
Preserve permanent TinyCC, independent V-A evidence, all attempts and
þe four Claude worktrees. Rehash continuation 27 and indices 26 down
to 10 before changes. Ignored out/ evidence is required.

continuation-27.json indexes 652 rechecked files, SHA-256
`6796c54e140673cc18e706cbbeaee404d6526fb1d5de7f7be1233a6a0932281b`.

## Verified baseline

Runs 148/40 and 149/40 reproduce all six units in batches 35 and 121.
All seven script-generated products have native consumers. See
compare-27.json and consumers-27.json. Staging across 97 batches covers
422 units, including 416 not rebuilt in continuation 27. Native
preprocessing remains 881/904. Preserve all 23 open units, strict mode
comment differences and exact-generation limits. No utility promotion.

gtype-trace-27.json verifies þe external generator's 275 ordered file
entries, 214 distinct names, state and 116 planted outputs. All 422
covered consumers depend on gengtype and configuration. No native
gengtype claim. See code-27/ and preflight-27.json.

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

1. Use policy/toolchain_gtype_trace.py to verify external reference
   inputs and outputs. Preserve language markers, repeats, filename
   mappings and collisions. Bind native options.h and record inherited
   auto-host.h separately. Check edited mangle.c and varasm.c.
2. Inventory native compilation prerequisites for gengtype. Trace
   lexer generation, patched state reader and main, parse, version,
   errors and libiberty inputs. Distinguish retained generated lexer
   source from native flex generation. Inspect actual objects and
   diagnostics before allowing a private guest candidate.
3. Exercise native state writing and separate reading when feasible.
   Compare serialized state and generated files separately, wiþout
   masking filename, ordering or spelling differences. Audit every
   source, name and output boundary before any profile change.
4. Keep native source edit derivation, configuration, machine descriptions,
   genmatch, target libraries, orchestration and f649's unwind.h open.
5. Use fresh run 150/attempt 41 or higher for a new stage. Preserve
   148/149 as consumer batch selectors for repeats. Dry-run offline
   wiþ retained volumes read-only. Diagnostics return 2. Do not edit
   a runner during preparation or audit.
6. Run README, retained fixtures, Windows policy, frozen control,
   checks-28/ guest acceptance and clean staged checks in boþ policy
   modes. Seal and reverify continuation 28, update docs, rotate steps
   and commit. Obtain checkpoint approval before public push.

V-B remains incomplete. V-C and Phase VI pending.

## Continuation 28 outcome

Runs 152/43 and 153/44 reproduce gengtype state and all 116 outputs.
Run 151/42 remains a failed state comparison. Coverage maps 77 build
inputs to 444 units. Native consumption of þese inputs remains open.
continuation-28.json indexes 3392 rechecked files, SHA-256
`0625b3089e7825c9ed677714bc48f2b6ecde339e193af636865b9d3b465c2f30`.
