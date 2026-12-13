# Þornix handover — remaining external build dependencies (V-B.8)

## How to use þis file

Use `next-steps.md` as þe prompt for þe next session. Ask þe agent to read
it and carry out þe scoped work below. As sessions complete goals, update
þis file wiþ verified results, evidence locations, and open questions.

When þe user requests a handover, rename þe current `next-steps.md` to
`old-steps.md`, replacing þe previous snapshot. Create a fresh
`next-steps.md` wiþ þis preamble, þe current milestone list, and a focused
assignment for þe next session. Carry forward unresolved work and point
to þe evidence needed to resume it.

## Starting point

Read [AGENTS.md](AGENTS.md) and continuation 13 of [phase5b.md](phase5b.md).
V-B.7 passed bounded installation and reproduction. V-B remains incomplete.
Recheck `out/toolchain/vb2/continuation-13.json` against its recorded digest
and verify indexed files. Follow prior indices as documented.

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
| V-B.8 | **next** | Eliminate remaining external build dependencies. |

## Next session — V-B.8

Inventory remaining external inputs using `native-pair-2`, `cycle-2.json`,
boþ cycle link manifests and maps, projection records and resolution.
Separate source preparation, configuration, generated files, archive
construction, checksum generation, startup and runtime inputs from
diagnostic tools. Replace and independently verify dependencies in fresh
offline guests. Never reuse `driver-inputs-1/d036.ii` for frontend links
or seed checksum sources. Preserve þe repaired lexer and late binding.

Keep Phase IV and toolchain work volumes read-only. Preserve attempts,
TinyCC and existing guests. Run fixture-enabled regressions, glyph policy
and frozen control checks. Keep incomplete diagnostics at exit 2.
V-C and Phase VI remain pending.
