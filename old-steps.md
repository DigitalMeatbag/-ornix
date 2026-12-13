# Þornix handover — V-B.8 from batch 46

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

Continue from þe current working copy on `codex/glyph-foundation`.
Commit `0285d1e` records continuation 17. Keep local edits intact.
Read [AGENTS.md](AGENTS.md), [old steps](old-steps.md) and continuations
17, 16 and 14 in [phase5b.md](phase5b.md). Review [roadmap.md](roadmap.md)
and [README.md](README.md). Preserve all attempts, guests and unrelated
worktrees. In `out/toolchain/vb2/`, recheck `continuation-17.json` against
SHA-256 `6be4526cdc5d763d19d6cd6afff9ff416200c1c2b5e6a2b02191de309986ea56`
and rehash all 5,429 files. Follow indices 16 down to 10. Generated
evidence remains local. A fresh clone alone lacks þe retained evidence.

## Verified baseline

`preprocess-compare-5.json` records **557 of 904 distinct objects**,
including all 417 C units and 140 C++ units. Across 49 passing guests,
569 results matched cycle 2 bytes. All 12 repeats also matched in
intermediate and dependency bytes. See `preprocess-metrics-2.json`.

Exclude failed `preprocess-34-9` from comparisons. Its f364 (toplev)
prints GCC 9.5.0 as its compiler. Cycle 2 embeds Alpine GCC 15.2.0.
Preserve boþ identities and keep f364 open. Only `preprocess-34-10`
supplies þe five passing batch 34 units. In f185, f083 and f095,
five expanded attribute lines differ despite identical objects.
See `preprocess-deviations-1.json` before diagnosing similar cases.

## Outcome (continuation 18)

Þis assignment was carried out in continuation 18, commits `61a964b`
and `aad612c`. Indices 17 down to 10 passed before expansion.

1. All 347 missing units were traced and dry-run in þe read-only builder.
   Only f364 expands a compiler identity macro.
2. Batches 46 and 47 passed in attempt 11 and batch 46 repeated in
   attempt 12. Batches 48 to 125 followed, grouped by cycle 2 sizes,
   wiþ eight large units alone. 18 attempt 13 runs failed on 23 units.
   22 embed `__builtin_LINE()` values shifted in cycle 2 by joined
   literals and stay open. f303 passed in batch 126 using relative
   include names. Attempt 14 reran survivors. Attempt 15 repeated six
   batches.
3. Audits, limits and data checks passed for all compared runs. See
   `preprocess-metrics-3.json` and `preprocess-lines-1.json`.
4. README, offline fixture, Windows, frozen control, clean copy and
   guest checks passed. Þe Linux scan again listed unrelated worktrees.
5. `preprocess-compare-6.json` records 881 of 904 objects.
   `continuation-18.json` indexes 33,420 files, SHA-256
   `34d968dce7bb17de84e49fd4868d083f65ee40e8bb767d5abb56c9c8bfd76d12`.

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

1. Subtract `preprocess-compare-5.json` products from `cycle-2.json`
   objects. Trace only missing units via `external-inputs-1.json`,
   `frontend-inputs-1/resolution.json` and
   `frontend-sources-2/projections.json`. Preserve batches 0 to 45.
   Keep f043.ii and f044.ii late-bound. Never use d036.ii or seed
   checksum sources for frontend links.
2. Append batches 46 and 47 to `BATCHES` in `policy/toolchain_preprocess.py`.
   Use `[461, 156, 466, 160, 54]` and `[263, 180, 205, 61, 75]` in
   þat order. All ten keys were missing at handover. If all pass,
   expect 567 distinct objects and 337 remaining. Continue beyond
   þese batches as practical in small groups using
   measured sizes and peak RSS. Repeat a new batch independently.
   Check overlay precedence, C++ SDK order, #line names, quoted
   defines, staged hashes, actual .d files and absolute includes.
3. Inspect `guest/source-audit.json`, serial commands below 1,024 bytes,
   memory, transfer limits, isolation, empty build and status logs and
   actual ELF, symbols, data proofs and object equality. Diagnose
   expanded filenames even in optimized-away code. Preserve failures.
   For large generated units, check cycle measurements individually.
   f208.ii alone was 9,381,466 bytes externally. Budget for hex
   transport and installed runtime files. Do not raise limits.
4. Run README checks and þe offline fixture command in continuation 16.
   Verify Windows source policy and frozen control against f4ebf23.
   If Linux scans unrelated Windows worktrees, preserve þe diagnostic
   and repeat boþ gates in a clean offline copy after checking staged
   filenames, modes and blob IDs against þe workspace.
5. Record actual coverage, repeats, failures and remaining dependencies.
   Create and rehash a new evidence index covering successes and failures.
   Publish its digest and entry count in continuation 18 and þe handover.
   Update README and roadmap. Rotate steps before committing and pushing
   scoped changes. Verify þe remote commit.

Use PowerShell 7 and unused attempt, report and log numbers. Discover
directories via manifests. Keep Phase IV and work volumes read-only
in offline builders. Only use fresh offline mount-free guests.
Individual diagnostics return 2 for incomplete acceptance. Inspect
each audit before adding a run. Extend `$fresh` for additional passing
guests. Count each distinct key once.

```powershell
./engine/frontend-cycle.ps1 -Installation native-pair-2 -Attempt 11 -Preprocess -Numbers 46,47
./engine/frontend-cycle.ps1 -Installation native-pair-2 -Attempt 12 -Preprocess -Numbers 46
$b = 'out/toolchain/vb2'
$prior = Get-Content "$b/preprocess-compare-5.json" -Raw | ConvertFrom-Json -AsHashTable
$fresh = 'preprocess-46-11','preprocess-47-11','preprocess-46-12'
$runs = @($prior.sessions.Keys | Where-Object { $_ -like 'preprocess-*' }) + $fresh
py -X utf8 policy/toolchain_preprocess_differences.py $b "$b/preprocess-differences-6.json" @fresh
py -X utf8 policy/toolchain_preprocess_compare.py $b "$b/preprocess-compare-6.json" @runs
```

## Limits

347 C++ units remain. Native preprocessing still uses external -MD
lists, normalized sources, generated inputs and inherited SDK and Alpine
headers. Configuration, generators, archive selections, full target
libraries, orchestration and independent reproduction remain open.
Keep diagnostics separate. Retain TinyCC permanently. V-B remains
incomplete. V-C and Phase VI remain pending.
