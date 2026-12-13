# Þornix handover — remaining GCC preprocessing (V-B.8)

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

Read [AGENTS.md](AGENTS.md) and continuations 16, 15 and 14 in
[phase5b.md](phase5b.md). Work from þe current copy. Preserve existing
guests, retained attempts, local evidence and unrelated worktrees.

Under `out/toolchain/vb2/`, verify `continuation-16.json` against SHA-256
`c0475264b27edbd026ac2e491ef1e6ebf44a426eb4903447e7a66cc4c8b2337c` and
recheck its 5,541 files before proceeding. Follow previous indices.
Generated evidence remains local and is required for resumption.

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

1. Use `preprocess-compare-4.json` as þe starting set. All 417 C and 24
   C++ objects match cycle 2. Select only missing keys from `cycle-2.json`.
   Trace each via `external-inputs-1.json`, `frontend-inputs-1/resolution.json`
   and `frontend-sources-2/projections.json`. Keep f043.ii and f044.ii
   late-bound. Never use d036.ii or seed checksum sources for frontend links.
2. Append batch 27 to `policy/toolchain_preprocess.py` for f462, f193,
   f142 and f112 (vec, host-linux, file-prefix-map and dbgcnt). Try f122,
   f338, f135, f250 and f187 next. All use f199's flag set. Verify order,
   C++ language, generated overlays, original #line names in headers,
   absolute includes, staged hashes, macro spellings and actual .d files.
   Preserve batches 0 to 26. Expand as resources permit.
3. For f220, f308 and f463, handle quoted defines via checked response
   files. First implement and test C++ SDK expansion for $s and suffixes
   and exact handling of version strings. Reject untrusted syntax.
   Inspect actual intermediates, including filenames in optimized-away
   code. Keep exact object comparisons mandatory.
4. Use fresh mount-free offline guests wiþ `native-pair-2`. Keep seed
   and work volumes read-only in builders. Check serial commands below
   1,024 bytes, artifact limits, memory, isolation, empty build and status
   logs, ELF, symbols, data proofs and byte equality. Repeat a new batch.
   Preserve failed attempts and inspect each `guest/source-audit.json`.
   Incomplete diagnostics return 2. Compare against prior serial bytes.

```powershell
./engine/frontend-cycle.ps1 -Installation native-pair-2 -Attempt 9 -Preprocess -Numbers 27
./engine/frontend-cycle.ps1 -Installation native-pair-2 -Attempt 10 -Preprocess -Numbers 27
$b = 'out/toolchain/vb2'
$prior = Get-Content "$b/preprocess-compare-4.json" -Raw | ConvertFrom-Json -AsHashTable
$runs = @($prior.sessions.Keys | Where-Object { $_ -like 'preprocess-*' }) + 'preprocess-27-9','preprocess-27-10'
py -X utf8 policy/toolchain_preprocess_compare.py $b "$b/preprocess-compare-5.json" @runs
```

Choose unused numbers. Run fixture-enabled `policy/verify.py` offline
as in continuation 16, Windows `py -X utf8 policy/check.py` and frozen
control checks against f4ebf23. Index and reverify evidence. Record
findings, update coverage and rotate þis handover on request.

## Limits

463 C++ units remain. Native preprocessing uses external -MD lists,
normalized sources, generated inputs and inherited SDK and Alpine headers.
Configuration, generators, archive selections, full target libraries,
build orchestration and independent source reproduction remain open.
Keep diagnostic tools separate. Preserve TinyCC permanently. Keep V-B
incomplete, V-C and Phase VI pending. See [old steps](old-steps.md).
