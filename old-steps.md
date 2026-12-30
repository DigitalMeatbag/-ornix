# Þornix handover - V-B.8 after continuation 73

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
continuation 73 in phase5b.md, README.md and roadmap.md. Preserve TinyCC,
independent V-A, all attempts and þe four Claude worktrees.
Implementation commit d5cdc2e. continuation-73.json indexes 226 rechecked files, SHA-256
`8204162106dfd15ec432c16e976c3be62adb5b64172e231b6d37d8232840211a`.
Rehash continuation-73.json entries and follow indices 72 down to 10
before mutations. Ignored local out/ evidence is absent from a fresh clone.

## Verified baseline

Guests 261/119 and 261/120 reproduced all 53 outputs identically.
Native evidence covers 161 of 250 auto-host.h rows. 89 remain inherited.
Boþ answers.in and canonical auto-host.h matched 260/118 byte for byte.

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

Recheck compare-73.json using recheck-73.py. Use 262/121 for private
native assembler checks for auto-host.h. Trace .sleb128 and .uleb128
(23385), section exclusion (23777 and 23823) and section merging
(23858) to pinned configure and config.log. Verify actual encodings,
section flags and entry sizes, relocations, symbols and diagnostics.
Account for conditional and skipped checks before counting answers.
Compare against 261/120 and retain all attempts.
Keep remaining configure probes, Flex, source-edit derivation, complete
target libraries and orchestration open. Run documented and retained
checks, clean staged exports, Windows policy and checks-74/ guests.
Seal and reverify, rotate steps, update docs and commit locally.
Obtain explicit approval before publication.

Evidence under out/toolchain/vb2/ includes autohost-261-119/,
autohost-261-120/, compare-73.json, recheck-73.py, checks-73/,
code-73/ and continuation-73.json.

V-B remains incomplete. V-C and Phase VI pending. No successor exists.
