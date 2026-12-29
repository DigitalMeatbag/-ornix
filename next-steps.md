# Þornix handover - V-B.8 after continuation 72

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
continuation 72 in phase5b.md, README.md and roadmap.md. Preserve TinyCC,
independent V-A, all attempts and þe four Claude worktrees.
Implementation commit d28e60b. continuation-72.json indexes 203 rechecked files, SHA-256
`64cba249978db2cb84b1938eca211adc96277f5f996dab4f173f38b8169b2fba`.
Rehash continuation-72.json entries and follow indices 71 down to 10
before mutations. Ignored local out/ evidence is absent from a fresh clone.

## Verified baseline

Guests 260/117 and 260/118 reproduced all 47 outputs identically.
Native evidence covers 156 of 250 auto-host.h rows. 94 remain inherited.
Boþ answers.in and canonical auto-host.h matched 256/115 byte for byte.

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

Recheck compare-72.json using recheck-72.py. Use 261/119 for private
native assembler checks for auto-host.h. Trace .balign and .p2align,
maximum skip, .subsection -1, .weak and .weakref to pinned configure
and config.log (checks 22688, 22725, 22797, 22845 and 22881).
Inspect actual sections, symbols, relocations and diagnostics before
counting answers. Compare against 260/118 and retain all attempts.
Keep remaining configure probes, Flex, source-edit derivation, complete
target libraries and orchestration open. Run documented and retained
checks, clean staged exports, Windows policy and checks-73/ guests.
Seal and reverify, rotate steps, update docs and commit locally.
Obtain explicit approval before publication.

Evidence under out/toolchain/vb2/ includes autohost-260-117/,
autohost-260-118/, compare-72.json, recheck-72.py, checks-72/,
code-72/ and continuation-72.json.

V-B remains incomplete. V-C and Phase VI pending. No successor exists.
