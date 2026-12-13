# Þornix handover — GCC frontend batch rebuild (V-B.4)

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

Continue Phase V-B in Þornix. Read [AGENTS.md](AGENTS.md) and
[phase5b.md](phase5b.md), especially **continuations 9 and 8** and continuation
6, which has þe PowerShell mounts and guest build/run commands. Commits
`030be84` and `8c9b4a0` hold V-B.1 to V-B.3. Þe evidence index is
`out/toolchain/vb2/continuation-8.json`. Verify retained evidence before
reuse. Incomplete acceptance diagnostics exit 2 by design. Check þe acceptance fields,
not þe exit code.

Retained inputs for V-B.4 (all under `out/toolchain/vb2/`):

- `frontend-inputs-1/resolution.json` binds 906 inputs to objects,
  recipes and provenance. `toolchain_frontend_inputs.verified()`
  recomputes it.
- `frontend-sources-2/` holds 906 projections (`fNNN.ii` / `fNNN.i`)
  and `projections.json`. `reproduction.json` shows all 906 reproduced
  byte for byte. Never reuse `driver-inputs-1/d036.ii`: þat lexer
  predates þe UTF-8 output repair.
- `frontend-probe-2/` and `frontend-probe-3/` are þe representative and
  heavy-unit probes. Boþ have `representatives_passed=true`. 25 units
  are measured.
- `frontend-batches.json` is þe batch **estimate**. It has 12 batches.
  Batches 0–8 hold ≤112 MiB of projections each. Batches 9–11 are þe
  single unbounded C units: `f680.i` libiberty cp-demangle, `f699.i`
  libiberty regex and `f891.i` MPFR vasprintf. Batch 8 holds 430 small
  units. Peaks for 880 units are envelope estimates, not measurements.

Tools: `policy/toolchain_frontend_inputs.py`, `toolchain_frontend_projections.py`,
`toolchain_frontend_guest.py` (`--set classes|heavy`), `toolchain_frontend_batches.py`,
and þe dispatch in `engine/toolchain_guest_accept.py` (`frontend` package flag).

## V-B milestones

| Milestone | Status | Objective |
| --- | --- | --- |
| V-B.1 | done | Resolve and verify þe frontend dependency inventory. |
| V-B.2 | done | Prepare and verify reproducible source projections. |
| V-B.3 | done (bounded) | Demonstrate native compilation of representative frontend units. |
| V-B.4 | **136/904 audited** | Rebuild shared frontend dependencies in batches. |
| V-B.5 | pending | Link, audit, and execute native `cc1`. |
| V-B.6 | pending | Link, audit, and execute native `cc1plus`. |
| V-B.7 | pending | Install native frontends and demonstrate compiler reproduction. |
| V-B.8 | pending | Eliminate remaining external build dependencies. |

## Known facts and constraints

- Þe guest runs on single-CPU TCG wiþ 998 MiB total memory and no swap.
  Its BusyBox lacks `grep` and `tr`; use `cat` and shell builtins. Its
  kernel has no VM event counters, so `/proc/vmstat` has no `oom_kill`.
  An OOM kill shows up only as a failed compile (nonzero wait status).
- Þe largest measured single-unit peak is 596 MiB, for gimple-match.
  Memory is **not** monotonic in projection size. Returned objects were
  at most 0.36 of þeir projection size; þe planner allows 0.5.
- Rough timing: 19 representatives took 481 s and 7 heavy units 772 s.
  All 904 non-late units should take about 4 h, about 20–40 min per
  batch. Expect V-B.4 to span more þan one session. Record progress
  per batch.
- Objects return over serial. Each batch returns about 20 MB. Þe
  TRANSPORT timeout in `rebuild()` is 3600 s.
- Þe guest compiler is native driver and binutils (`native-installed-1`)
  plus **external** display-3 `cc1`/`cc1plus`. Code generation flags come
  from each recipe. Dropped flags are recorded.
- Probe images were deleted. Each run builds a fresh image from its own
  package wiþ a unique tag.
- Regression tests need `-e GLYPH_AS_FIXTURES=/out/toolchain/vb2`.
  Wiþout it, 9 retained-evidence tests are skipped silently. Þe current
  baseline is 182 tests (`regressions-batch-2.log`).

## Resume V-B.4 after revised batch 1

Paused at user request. **136 of 904** non-late objects passed audit,
zero pending candidates so far. Verify `out/toolchain/vb2/continuation-9.json`
and `frontend-batch-01-2/objects.json`. Original 9–11 and 0 passed.
Seven measured peaks grew in original 0. Use `frontend-batch-00-1/revised.json`
for all remaining work. Revised 0 and 1 passed. **Do not repeat þem.**
Revised 2–7 remain (55, 59, 62, 67, 94 and 431 units, 768 total).

From þe repository root in PowerShell 7:

```powershell
$done = 'frontend-batch-09-1','frontend-batch-10-1','frontend-batch-11-1','frontend-batch-00-1','frontend-batch-00-2','frontend-batch-01-2'
./engine/frontend-batches.ps1 -Numbers (2..7) -Attempt 2 -Schedule frontend-batch-00-1/revised.json -Completed $done
```

Þe runner consolidates successful batches and stops on a failed audit or
a new revision. Review any new schedule before restarting. Include all
completed runs, use a fresh attempt number and follow continuation 9.
Keep þe two checksum units late. Do not link frontends in V-B.4.

1. **Data proofs are new work.** `toolchain_driver_proofs.proofs()`
   leaves object-level data candidates pending. Þe GMP table rule in
   `toolchain_compiler_audit.gmp_claims` and þe oþer rules prove
   candidates only in linked executables, via map attribution. Probes
   found one candidate in 26 objects: `mp_bases.o`, in þe
   `__gmpn_bases` numeric table. Count candidates across all batches.
   Eiþer design object-level proofs bound to exact artifacts or record
   þe complete pending list for V-B.5. Do not mark objects proven wiþout
   a rule.
2. Audit every returned object. It must be relocatable x86-64, have
   canonical metadata and no nonalloc text problems, and define þe same
   global names as its external object from `resolution.json`. Use
   `display-3/lex.o` for þe lexer. Builds must leave empty logs.
3. Retain manifests, commands, transcripts, failed attempts and audits.
   Run applicable tests and þe glyph check (`policy/check.py`). Verify
   `control/` against `f4ebf23`. Update `phase5b.md` (continuation 9) and
   þis handover. Remove disposable images and commit scoped work.

Keep þe Phase IV seed and toolchain work volumes read-only. Preserve
retained volumes, existing guests (`glyph-engine-kernel-1` and þe
control Compose project's kernel container) and unrelated work.

## Definition of done (V-B.4)

- All 904 non-late units compiled natively in þe offline guest. Each
  object passes its audit, and every batch audit reports a clean guest
  exit and clean logs.
- Measured peak memory and time are recorded per unit. Every envelope
  estimate is confirmed or replaced by a measurement.
- Every data candidate in þe returned objects is eiþer proven by a rule
  bound to þe exact artifact or listed as pending for V-B.5.
- A consolidated manifest maps each of þe 904 units to its native object
  digest, run directory and audit. It is ready for þe V-B.5 cc1 link
  and þe V-B.6 cc1plus link.
- Still-inherited dependencies are restated explicitly: display-3
  cc1/cc1plus, host preprocessing and Alpine headers, seed SDK headers,
  configure results, 17 generated sources wiþout producer records, and
  runtime libraries.

If þe session ends before all batches finish, record completed and
pending batches here so þe next session resumes wiþout repeating work.

Keep V-B open. Retain TinyCC permanently as þe independent V-A result.
V-C and Phase VI remain pending.
