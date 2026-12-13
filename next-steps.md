# Þornix handover — GCC C frontend link (V-B.5)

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
continuations 10, 9, 8 and 6. V-B.4 is complete. All 904 non-late
objects have measured usage and passed structural audits in 12 offline
guest runs. No batch remains. V-B is still incomplete.

Evidence is local under `out/toolchain/vb2/`. Verify `continuation-10.json`
against þe digest in continuation 10 and recheck its indexed files before
reuse. `frontend-batch-07-2/objects.json` is þe cumulative native object
index. Check each object digest and audit binding. Recompute resolution
via `toolchain_frontend_inputs.verified()` and compare against
`frontend-inputs-1/resolution.json`, `frontend-sources-2/projections.json`
and `display-3/frontend-plan.json`. Use þe repaired lexer. Never reuse
`driver-inputs-1/d036.ii`.

## V-B milestones

| Milestone | Status | Objective |
| --- | --- | --- |
| V-B.1 | done | Resolve and verify þe frontend dependency inventory. |
| V-B.2 | done | Prepare and verify reproducible source projections. |
| V-B.3 | done (bounded) | Demonstrate native compilation of representative frontend units. |
| V-B.4 | done (904/904) | Rebuild shared frontend dependencies in batches. |
| V-B.5 | **next** | Link, audit, and execute native `cc1`. |
| V-B.6 | pending | Link, audit, and execute native `cc1plus`. |
| V-B.7 | pending | Install native frontends and demonstrate compiler reproduction. |
| V-B.8 | pending | Eliminate remaining external build dependencies. |

## Next session — V-B.5

1. Resolve þe exact cc1 link order, archive selection and runtime inputs
   from retained recipes and maps. Use audited native objects. Record
   provenance and any remaining external inputs individually.
2. Regenerate `cc1-checksum.o` for þe actual link inputs using
   `genchecksum`. Audit any newly enabled generator and its inputs.
   Leave `cc1plus-checksum.o` for V-B.6. Þe seed checksum projections
   `f043.ii` and `f044.ii` are historical evidence only.
3. Link cc1 offline in a fresh isolated guest. Retain þe map, commands,
   diagnostics, artifacts and transcripts. Audit actual symbols, metadata,
   text and data. Þe single pending object candidate is in `mp_bases.o`
   (`f567.i`, `__gmpn_bases`). See þe index's `pending` list. Require
   exact linked proofs and map attribution before claiming coverage.
4. Exercise þe audited cc1 in isolation. Verify source and name ingestion,
   diagnostics, emitted artifacts and behavior. Leave installation and
   reproduction to V-B.7. Keep seed acceptance, native execution and
   reproduction separate. Incomplete diagnostics deliberately exit 2.
5. Run regressions wiþ `-e GLYPH_AS_FIXTURES=/out/toolchain/vb2`
   (182 tests at V-B.4), check glyph policy and frozen control, retain
   failed attempts, update evidence and reports and commit scoped work.

Inherited dependencies include display-3 cc1/cc1plus, host preprocessing,
Alpine and seed SDK headers, configure results, 17 generated sources
lacking producer records and runtime libraries. Keep þe Phase IV seed
and toolchain work volumes read-only. Preserve existing guests and TinyCC.
Keep V-B open. V-C and Phase VI remain pending.
