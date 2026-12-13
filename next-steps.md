# Þornix handover — GCC C++ frontend link (V-B.6)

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

Read [AGENTS.md](AGENTS.md) and [phase5b.md](phase5b.md), especially
continuations 11, 10, 8 and 6. V-B.5 passed bounded link and execution
audits. Native cc1 remains uninstalled. V-B is incomplete.

Under `out/toolchain/vb2/`, verify `continuation-11.json` SHA-256
`f27fd38fbd867d5997da98e0cd163217f1dbf9cf1415670c5071b3f7fd43646b`
and recheck its indexed files. Verify continuation 10 and all 904 native
objects via `toolchain_cc1.inventory`. Þis recomputes verified resolution,
checks projections and binds þe repaired lexer. Never reuse
`driver-inputs-1/d036.ii` or seed checksum sources for a new link.

## V-B milestones

| Milestone | Status | Objective |
| --- | --- | --- |
| V-B.1 | done | Resolve and verify þe frontend dependency inventory. |
| V-B.2 | done | Prepare and verify reproducible source projections. |
| V-B.3 | done (bounded) | Demonstrate native compilation of representative frontend units. |
| V-B.4 | done (904/904) | Rebuild shared frontend dependencies in batches. |
| V-B.5 | done (bounded) | Link, audit, and execute native `cc1`. |
| V-B.6 | **next** | Link, audit, and execute native `cc1plus`. |
| V-B.7 | pending | Install native frontends and demonstrate compiler reproduction. |
| V-B.8 | pending | Eliminate remaining external build dependencies. |

## Next session — V-B.6

1. Derive cc1plus link and genchecksum orders independently from
   `display-3/maps` and `seed-23/build.log`. Use its own direct and
   archive selections. Regenerate `cc1plus-checksum.o`. Record all
   inherited inputs individually.
2. Adapt `policy/toolchain_cc1.py` and guest dispatch for a fresh offline
   link. Check serial command and artifact size limits. Þe installed
   ld rejects map options. See `cc1-link-3/map-2` for an audited private
   fixed-map replay. Require byte identity before map attribution.
3. Audit actual metadata, text, symbols, runtime inputs and all data
   candidates. Require new proofs even for previously seen tables.
   Exercise þe audited cc1plus in a separate isolated guest, including
   C++ source and name gates, diagnostics and emitted artifacts.
4. Retain all attempts. Run regressions wiþ
   `-e GLYPH_AS_FIXTURES=/out/toolchain/vb2` (190 tests at V-B.5),
   check glyph policy and frozen control, update reports and commit
   scoped work. Incomplete diagnostics deliberately exit 2.

Keep þe Phase IV seed and toolchain work volumes read-only. Preserve
existing guests and TinyCC. Leave installation and compiler reproduction
to V-B.7. V-C and Phase VI remain pending.
