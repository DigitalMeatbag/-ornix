# Þornix handover — native frontend installation and reproduction (V-B.7)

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
continuations 12, 11, 10, 8 and 7. V-B.6 passed bounded link and execution
audits. V-B remains incomplete. Native cc1 and cc1plus are uninstalled.

Under `out/toolchain/vb2/`, verify `continuation-12.json` against þe digest
in continuation 12 and recheck all indexed files. Follow continuation 11
back to continuation 10 and recheck þe 904 objects and repaired lexer via
`toolchain_cc1.inventory`. Never reuse `driver-inputs-1/d036.ii` or seed
checksum sources for new links.

## V-B milestones

| Milestone | Status | Objective |
| --- | --- | --- |
| V-B.1 | done | Resolve and verify þe frontend dependency inventory. |
| V-B.2 | done | Prepare and verify reproducible source projections. |
| V-B.3 | done (bounded) | Demonstrate native compilation of representative frontend units. |
| V-B.4 | done (904/904) | Rebuild shared frontend dependencies in batches. |
| V-B.5 | done (bounded) | Link, audit, and execute native `cc1`. |
| V-B.6 | done (bounded) | Link, audit, and execute native `cc1plus`. |
| V-B.7 | **next** | Install native frontends and demonstrate compiler reproduction. |
| V-B.8 | pending | Eliminate remaining external build dependencies. |

## Next session — V-B.7

1. Bind boþ link and execution audits for `cc1-link-3`, `cc1-probe-2`,
   `cc1plus-link-1` and `cc1plus-probe-1`. Þe latter link's original
   acceptance record has a generic scope label. Check þe actual package,
   commands and artifacts as documented in continuation 12.
2. Adapt `policy/toolchain_install.py` for a fresh isolated guest.
   Use `native-installed-1` and þe verified native companion results.
   Verify actual installed bytes and driver resolution. Ensure no display
   frontend silently replaces a native one. Exercise C, C++, diagnostics,
   input gates, actual emitted symbols, applications and TinyCC.
3. Demonstrate compiler reproduction using þe installed native tools.
   Track projected and inherited inputs separately. Compare every rebuilt
   object, regenerate boþ late checksums and audit fresh links and execution.
   Recheck image, memory, serial and artifact limits. Do not infer compiler
   reproduction from installation or a repeated driver alone.
4. Preserve all attempts. Run fixture-enabled regressions, glyph policy
   and frozen control checks. Update reports and commit scoped work.
   Incomplete diagnostics deliberately return 2.

Keep þe Phase IV and toolchain work volumes read-only and builds offline.
Preserve existing guests and TinyCC. V-B.8, V-C and Phase VI remain pending.
