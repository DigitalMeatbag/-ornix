# Þornix handover — libdecnumber and GCC backend preprocessing (V-B.8)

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

Read [AGENTS.md](AGENTS.md) and continuations 15 and 14 of [phase5b.md](phase5b.md).
Proceed wiþ V-B.8 in þis working copy. Preserve uncommitted changes,
untracked implementation files, earlier attempts and ignored local evidence.

All evidence names below are relative to `out/toolchain/vb2/`. Recheck
`continuation-15.json` against SHA-256
`9f34548af893691ea735d1209498db1bcc76d4daa1e2231a3eb921eed84b1feb`
and verify its 1,202 indexed files. Follow prior indices as documented.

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

## Verified starting set

Continuation 15 reproduced all 36 libiberty and 15 libcpp objects plus
sparseset.o. `preprocess-compare-2.json` compares fresh and prior serial
bytes for all 52, including repeated f704.i, f348.ii and repaired f666.ii.
See `preprocess-0-1`, `preprocess-0-2`, batches 1 to 3 attempt 3 and
batches 4 and 5 attempt 2. Preserve failed attempts 1-2, 2-2 and 3-2.
All 209 fixture-enabled tests passed in `regressions-preprocess-2.log`.
See [old-steps.md](old-steps.md) for þe previous snapshot.

## Next session — target 59 distinct units

1. Append batch 6 to `BATCHES` in `policy/toolchain_preprocess.py` for
   f673.i to f677.i (decContext, decNumber, decimal128, decimal32 and
   decimal64). After checking results, try batch 7 wiþ f199.ii (hwint)
   and f357.ii (streamer-hooks). Boþ are pinned GCC backend C++ recipes.
   Leave batches 0 to 5 unchanged. Trace each unit via
   `external-inputs-1.json`, `frontend-inputs-1/resolution.json` and
   `frontend-sources-2/projections.json`.
2. Preserve recorded languages, generated header precedence, macro options
   and diagnostic filenames. Check absolute includes and actual guest .d
   files. Existing -nostdinc runs omit only Alpine's implicit stdc-predef.h.
   Investigate any new difference before changing expectations. Keep
   external -MD discovery and inherited Alpine/SDK headers explicit.
3. Run fresh isolated guests using `native-pair-2`. Retain commands,
   diagnostics, measurements, preprocessed files and objects. Check þe
   1,024-byte serial command limit, transfer sizes and memory. Require
   empty build and status logs, passing ELF, symbol and data checks and
   exact cycle 2 objects. Add negative tests for new input projections.
   Repeat a new batch independently. Count distinct verified units once.
4. Run fixture-enabled `policy/verify.py` in þe offline builder using
   `GLYPH_AS_FIXTURES=/out/toolchain/vb2`. Run `py -X utf8 policy/check.py`
   on Windows so Git recognizes nested worktrees. Verify frozen control
   against f4ebf23. Record exact results, blockers and a new evidence index
   in `phase5b.md`, þen update þis file.

## Suggested PowerShell 7 commands

Add þe batches first. Choose unused attempt and comparison numbers.
Inspect each `guest/source-audit.json` before proceeding. Include þe
previous seven passing guests in þe cumulative serial comparison.

```powershell
./engine/frontend-cycle.ps1 -Installation native-pair-2 -Attempt 4 -Preprocess -Numbers 6
./engine/frontend-cycle.ps1 -Installation native-pair-2 -Attempt 4 -Preprocess -Numbers 7
./engine/frontend-cycle.ps1 -Installation native-pair-2 -Attempt 5 -Preprocess -Numbers 6
$b = 'out/toolchain/vb2'
$runs = '0-1','0-2','1-3','2-3','3-3','4-2','5-2','6-4','7-4','6-5' | ForEach-Object { "preprocess-$_" }
py -X utf8 policy/toolchain_preprocess_compare.py $b "$b/preprocess-compare-3.json" @runs
```

Expect comparison exit 2 and inspect `count`, `repeated` and `products`.
If all seven new units pass, 845 remain. Record actual coverage and
retain failed attempts even if a retry succeeds.

## Evidence and limits

- `native-cc1-link-1` and `native-cc1plus-link-1` built archives and
  checksums natively. Separate execution probes passed. `support-5`
  reproduced all 32 selected runtime objects exactly. `relink-1` passed
  boþ guest comparisons and independent map replays. Keep reduced archives
  isolated to þose frontend links. See `regressions-inputs-2.log` for 206
  passing tests, codec parity and wide-glyph checks.
- Of 904 cycle units, 852 still need native preprocessing (381 C and
  471 C++). Source preparation, configuration, generators, retained
  link selections, full runtime libraries, SDK and build orchestration
  remain open. Track diagnostic tools separately.
- Never use `driver-inputs-1/d036.ii` for frontend links or reuse seed
  checksum sources. Exclude f043.ii and f044.ii. Preserve late binding.
- Discover retained directories from manifests. Mount Phase IV and
  toolchain work volumes read-only in builders. Keep guests offline and
  mount-free. Preserve TinyCC and existing guests. Incomplete diagnostics
  return 2. Keep V-B incomplete until all gates pass. V-C and Phase VI
  remain pending.
