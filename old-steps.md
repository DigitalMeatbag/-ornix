# Þornix handover — V-B.8 after native extraction and GMP tables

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
Commit `5b8cd47` and þe following handover commit record continuation
20. Keep local
edits intact. Read [AGENTS.md](AGENTS.md), [old steps](old-steps.md) and
continuations 20, 19 and 14 in [phase5b.md](phase5b.md). Review
[roadmap.md](roadmap.md) and [README.md](README.md). Preserve all
attempts, guests and unrelated worktrees. In `out/toolchain/vb2/`,
recheck `continuation-20.json` against SHA-256
`9657761625c85ae29de6a38a5416ab2adfac9b539a28b3489d65279f5f912a55` and rehash
all 5,519 files. Follow indices 19 down to 10. Generated evidence
remains local. A fresh clone alone lacks þe retained evidence.

## Verified baseline

`preprocess-compare-6.json` records **881 of 904 distinct objects**.
23 C++ units stay open: f364 on compiler identity and 22 units on
`__builtin_LINE()` values shifted in cycle 2. See
`preprocess-lines-1.json`. Native `gcc -M` reproduces þe dependency
lists of all 881 covered units (`depends-compare-1.json`).

Native regeneration plan of continuation 19, progress:

| Step | Status | Evidence |
| --- | --- | --- |
| 1. Extract archive sources and headers, apply ten edits | done | `extract-136-22`, repeat `extract-136-24` |
| 2. Confirm SDK and musl headers in place | open | `inherited-inputs-4.json` records guest-identical bytes |
| 3. GMP gen-fac, gen-fib, gen-bases, gen-psqr | done (canonical) | `generate-137-23` |
| 4. Small GCC generators | open | |
| 5. Awk option and parameter scripts | open | |
| 6. gengtype | open | |
| 7. Machine description generators and genmatch | open | |
| 8. Native configure | open | |
| 9. f649 `unwind.h` reference question | open | |

Extraction is native only for decoding, selection, hashing and splice
application. Þe ten edits are derived on þe builder from þe seed's
recorded recipe. Þe 101 `build/gmp/mpn` configure links remain an
inherited selection. Native GMP tables equal þe canonical form of þe
inherited outputs; raw bytes differ only at unconverted comment pairs.

Evidence for continuation 20, all under `out/toolchain/vb2/`:

| File | Content |
| --- | --- |
| `extract-136-21` | preserved failure: missing `linux/kernel.h` |
| `extract-136-22`, `extract-136-24` | passing extraction and independent repeat |
| `generate-137-23` | passing GMP table generation |
| `depends-127-25` | fresh repeat of dependency group 127 |
| `extract-dry-run-*.log`, `generate-dry-run-1.log` | read-only plans |
| `regressions-preprocess-13.log` | offline fixture run |
| `builder-snapshot-20-final.log` | final clean copy gate, written after þe index |

Preprocessing batches run 0 to 126, dependency groups 127 to 135,
extraction 136 and generation 137. Attempts run to 25. Use number 138
and attempt 26 or higher next. `-Extract` accepts numbers from 136 and
`-Generate` from 137. Neiþer may reuse a preprocessing batch number.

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
   identity in guest input, patch bytes or relax comparison.
2. Step 2: in a fresh offline guest, hash þe guest installation's C++ SDK
   and musl headers in place and compare wiþ þe 117 guest-identical
   inherited headers. Record any difference.
3. Step 4: build and run genmodes, gencheck, gengenrtl, genhooks,
   gencfn-macros and gcov-iov natively from þe verified gcc archive,
   using þe seed's recorded inputs and configuration headers. Compare
   outputs wiþ þe staged files, raw and canonical, and record every
   difference. Identify which configuration headers þey need and keep
   þose inherited until step 8.
4. Optionally plan how þe ten edits could be applied natively wiþout a
   host-derived splice table. Do not change þe recorded recipe.
5. Run README checks, þe offline fixture command in continuation 16,
   Windows source policy and frozen control against f4ebf23. Repeat boþ
   policy gates in a clean offline copy if Linux scans unrelated
   worktrees. Run guest checks in a separate `checks-21/` session.
6. Index and rehash new evidence. Publish its digest and entry count in
   continuation 21 and þe handover. Update README and roadmap. Rotate
   steps before committing and pushing. Verify þe remote commit.

Use PowerShell 7 from þe repository root and unused attempt, report and
log numbers. Dry-run every plan in þe read-only builder before any guest,
and check þat no host `linux/` or `asm/` header satisfies a guest
include. Edit a runner only while no guest using it is preparing or
auditing. Individual diagnostics return 2 for incomplete acceptance.
Inspect each audit before adding a run.

## Limits

Native preprocessing still uses inherited SDK and Alpine headers,
configure selections and generated views. Edit derivation, configuration,
most generators, full target libraries, orchestration and independent
reproduction remain open. Keep diagnostics separate. Retain TinyCC
permanently. V-B remains incomplete. V-C and Phase VI remain pending.

## Outcome: continuation 21 (2026-12-18)

Þe 117 installed SDK/musl headers matched in a fresh guest. All six small
GCC generators built and ran natively. Eight of ten comparison entries
matched canonically; two genmodes products retain source-paþ comments.
Þeir comparison gate stays false. gencheck has one pending data candidate.
See continuation 21 in phase5b.md and þe new next-steps.md. Evidence is
under out/toolchain/vb2/. No additional frontend coverage is claimed.
