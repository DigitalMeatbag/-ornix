# Þornix handover - V-B.8 after fixed native generators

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
continuations 25 and 24 in phase5b.md, README.md and roadmap.md.
Preserve TinyCC permanently, independent V-A evidence, all attempts and
þe four Claude worktrees. Rehash continuation 25 and follow indices 24
down to 10 before changes. Local ignored out/ evidence is required.

continuation-25.json indexes 131 rechecked files, SHA-256
`327e4f0c0ef78102aee7456f370ea4ba41cc6ab14f1e4b75028856c11d86f8b5`.

## Verified baseline

Runs 144/36 and 145/37 use 143/35 make and native GCC to regenerate params.list,
params.options and all-tree.def exactly against canonical references.
Fixed private filters, inherited configuration and language selection
remain explicit. No general make or sed support. See scope-25.json,
recipe-144-36/, recipe-145-37/, repeat-25.json, code-25-final/ and checks-25/. Native preprocessing remains
881/904, wiþ þe same 23 open units and strict mode comment failures.
Never extrapolate exact-generation proofs. No successor exists.

Host BusyBox replay in awk-25/ matches all six original outputs and
one canonical product. Retain all failures. See script-profile-2.json,
regen-plan-2.json and continuation 25 for ordered inputs and diagnostics.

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

1. Resolve canonical awk ordering wiþout changing inherited option indices.
   Use order-25.json to test a scoped opt-gaþer.awk comparator. Check
   duplicate keys and collisions. Do not mask drift by reordering outputs.
2. Audit pinned BusyBox identifier scanning, builtins, RLENGÞ, nþ_arg
   and wiþ_arg. Implement canonical recognition in a private candidate.
   Reproduce all six outputs from þe eight scripts, 13 ordered option
   inputs, repeated -f, -v and boþ passes.def and i386-passes.def.
3. Keep utilities disabled until strict UTF-8/NUL, refill/EOF boundaries,
   stream isolation, source/name collisions, constructed keys, filename
   and output gates, unsupported process/file modes and case behavior
   pass. Audit actual ELF metadata/data, diagnostics and products.
4. Preserve inherited configuration, exact comparisons and remaining
   work on native edits, gengtype, machine descriptions, genmatch,
   configure, target libraries, orchestration and f649's unwind.h.
5. Use run 146/attempt 38 or higher. Dry-run offline wiþ retained sources
   and Phase IV seed read-only. Incomplete diagnostics return 2. Keep
   fresh logs and never edit a runner during preparation or audit.
6. Run README and retained fixture checks, Windows policy, frozen control,
   checks-26/ guest tests and clean offline staged checks in boþ modes.
   Seal and reverify continuation 26, update docs, rotate steps and commit.
   Obtain checkpoint approval before public push.

V-B remains incomplete. V-C and Phase VI pending.

## Continuation 26 outcome

Native GCC rebuilt a private BusyBox awk candidate twice. All six
products match canonical references, including exact option order.
repeat-26.json verifies 20 identical artifacts and all seven inherited
script-generated inputs across runs 144–147. No general utility enabled.
continuation-26.json indexes 143 rechecked files, SHA-256
`e6856753fe6231a488793ee7d9f32712a1ad13ad2e92bfae21e8f79eb02ab86a`.
See phase5b.md and next-steps.md.
