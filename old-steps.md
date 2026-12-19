# Þornix handover - V-B.8 after native gengtype reproduction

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
continuations 28 and 27 in phase5b.md, README.md and roadmap.md.
Preserve permanent TinyCC, independent V-A evidence, all attempts and
þe four Claude worktrees. Rehash continuation 28 and indices 27 down
to 10 before changes. Ignored out/ evidence is required.

continuation-28.json indexes 3392 rechecked files, SHA-256
`0625b3089e7825c9ed677714bc48f2b6ecde339e193af636865b9d3b465c2f30`.

## Verified baseline

Runs 152/43 and 153/44 reproduced serialized state and all 116 files
using retained lexer source, configuration and projected inputs.
Preserve failed run 151/42. See coverage-28.json for 76 headers and
gtype-desc.c mapped to 444 units. Native preprocessing remains 881/904.
Preserve 23 open units and strict mode comment differences. No profile
change. Runs 148/40 and 149/40 verify consumption of all seven prior
script products across six units.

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

1. Revalidate run 153, its native executable and input lineage. Bind
   staged files to actual native artifacts. Audit all 77 mappings,
   private filename changes, directives and distinct host views. Check
   for collisions and refuse missing or mixed origins.
2. Stage native gengtype inputs across covered units. Keep previous
   native script products. Separate staging from guest consumption.
3. Exercise representative guest batches including f189.ii and C/C++
   headers where feasible. Compare .ii, .d and .o bytes, inspect ELF
   and diagnostics and record exact consumer coverage.
4. Preserve open work on Flex, source edits, configuration, machine
   descriptions, genmatch, target libraries, native orchestration and
   f649's unwind.h. Keep exact-generation limits.
5. Use fresh run 154/attempt 45 or higher. Dry-run offline wiþ retained
   volumes read-only. Diagnostics return 2. Do not edit a runner during
   preparation or audit.
6. Run README, retained fixtures, Windows policy, frozen control,
   checks-29/ guest acceptance and clean staged checks in boþ policy
   modes. Seal and reverify continuation 29, update docs, rotate steps
   and commit. Obtain checkpoint approval before public push.

V-B remains incomplete. V-C and Phase VI pending.

## Continuation 29 outcome

Runs 154–157/45 consumed seven native gengtype products across 22 units.
All 66 files reproduced. Staging covers 444 units across 102 batches.
See routes-29.json for 46 remaining batches covering 70 products.
continuation-29.json indexes 1235 rechecked files, SHA-256
`4556a7ab1952f1e5a70bc4b0814222f21907f46b6c34f6602f0c6b416092210b`.
