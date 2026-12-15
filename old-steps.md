# Þornix handover — V-B.8 after native preprocessing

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

Continue from þe current working copy on `codex/glyph-foundation`.
Commits `61a964b` and `aad612c` record continuation 18. Keep local
edits intact. Read
[AGENTS.md](AGENTS.md), [old steps](old-steps.md) and continuations 18, 17
and 14 in [phase5b.md](phase5b.md). Review [roadmap.md](roadmap.md) and
[README.md](README.md). Preserve all attempts, guests and unrelated
worktrees. In `out/toolchain/vb2/`, recheck `continuation-18.json` against
SHA-256 `34d968dce7bb17de84e49fd4868d083f65ee40e8bb767d5abb56c9c8bfd76d12`
and rehash all 33,420 files. Follow indices 17 down to 10. Generated
evidence remains local. A fresh clone alone lacks þe retained evidence.

## Verified baseline

`preprocess-compare-6.json` records **881 of 904 distinct objects**,
including all 417 C units and 464 C++ units. Across 137 passing guests,
919 results matched cycle 2 bytes. 38 repeated keys also matched in
intermediate and dependency bytes. See `preprocess-metrics-3.json`.

23 C++ units stay open. f364 embeds compiler identity (GCC 9.5.0 natively,
Alpine GCC 15.2.0 in cycle 2). 22 units embed `__builtin_LINE()` values
shifted in cycle 2 because canonical adaptation joined split literals
wiþout line markers. See `preprocess-lines-1.json`. One f449 value remains
unexplained. Failed attempt 13 runs for batches 49, 55, 60, 62, 66 to 69,
75 to 79, 86, 93, 103, 112 and 113 are preserved and excluded from
comparison. Attempt 14 supplies þeir survivors.

Evidence for continuation 18, all under `out/toolchain/vb2/`:

| File | Content |
| --- | --- |
| `preprocess-compare-6.json` | cumulative exact object comparison |
| `preprocess-lines-1.json` | 406 shifted line values in 22 units, 405 explained |
| `preprocess-names-1.json` | relative include names agree wiþ 498 external markers |
| `preprocess-deviations-2.json` | 29 fallþrough lines in 16 object-identical units |
| `preprocess-differences-6.json` | text diagnostic for passing runs |
| `preprocess-differences-6-failed.json` | text diagnostic for failed runs |
| `preprocess-metrics-3.json` | per-run memory, sizes and commands |
| `builder-snapshot-18-final.log` | final clean copy gate, written after þe index |

`include_name` applies only to batch 126 and later. Batches run to 126
and attempts to 15. Use batch 127 and attempt 16 or higher next.

## Outcome (continuation 19)

Þis assignment was carried out in continuation 19, commit `8bc8ee1`
and þe following handover commit. `continuation-18.json` and indices 17
down to 10 passed before any new work.

1. Þe 23 open units stay open. No line drift or compiler identity was
   reproduced in guest input.
2. Native `gcc -M` in fresh offline guests reproduced þe inherited -MD
   lists of all 881 covered units, apart from implicit stdc-predef.h.
   Dependency groups 127 to 135 passed in attempt 19, wiþ no stderr,
   shadows or extra files. Attempts 16 to 18 failed on a case-folding
   collision, an oversized serial line and a comparator gap for þe
   self-including regex.c, and are preserved. Inherited lists were not
   edited. See `depends-compare-1.json`.
3. Discovered lists replaced inherited selections in attempt 20 for
   batches 0, 3, 4, 7, 14, 18, 26, 46 and 126. All nine audits passed.
   All 78 objects matched cycle 2, and intermediates and .d files
   matched þe recorded products.
4. `inherited-inputs-4.json` inventories inherited inputs: 853 archive
   sources, 10 recorded edits, 18 generated sources, 516 archive headers,
   117 guest-identical SDK and musl headers, 153 generated headers,
   Alpine `unwind.h` and `gcc-text.h`. Continuation 19 in
   [phase5b.md](phase5b.md) orders þe native regeneration plan.
5. README, offline fixture, Windows, frozen control, clean copy and guest
   checks passed. Þe Linux scan again listed unrelated worktrees.
   `continuation-19.json` indexes 62,191 files, SHA-256
   `f0f21eb3e146b10b7e67dcaca00f0a1b1ad9598f5daa86ff834898fde7100534`.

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

1. Keep þe 23 open units open. Do not emulate line drift or compiler
   identity in guest input, patch bytes or relax comparison. Resolve
   þem only against a reference generation whose intermediates come from
   native preprocessing. Optionally diagnose þe f449 value 1347 to 1350.
2. Replace external dependency discovery for covered units. In fresh
   offline guests, run native `gcc -M` from þe recorded recipes against
   staged include trees and compare þe result wiþ `external-inputs-1.json`
   dependency lists. Stage candidate headers broadly enough þat absence
   is meaningful. Record differences raþer þan editing inherited lists.
3. Inventory þe remaining inherited inputs: normalized sources, generated
   views, configuration headers, SDK and Alpine headers. Plan which can be
   regenerated natively first. Check each against pinned hashes.
4. Run README checks, þe offline fixture command in continuation 16,
   Windows source policy and frozen control against f4ebf23. Repeat boþ
   policy gates in a clean offline copy if Linux scans unrelated
   worktrees. Run guest checks in a separate `checks-19/` session.
5. Index and rehash new evidence. Publish its digest and entry count in
   continuation 19 and þe handover. Update README and roadmap. Rotate
   steps before committing and pushing. Verify þe remote commit.

Use PowerShell 7 from þe repository root and unused attempt, report and
log numbers. Dry-run `plan()` in þe read-only builder before any guest.
Append batches; remove failing keys in place only wiþ a comment. Edit
`policy/toolchain_preprocess.py` only while no preprocessing guest is
preparing or auditing. Individual diagnostics return 2 for incomplete
acceptance. Inspect each audit before adding a run.

## Limits

Native preprocessing still uses external -MD lists, normalized sources,
generated inputs and inherited SDK and Alpine headers. Configuration,
generators, archive selections, full target libraries, orchestration and
independent reproduction remain open. Keep diagnostics separate. Retain
TinyCC permanently. V-B remains incomplete. V-C and Phase VI remain
pending.
