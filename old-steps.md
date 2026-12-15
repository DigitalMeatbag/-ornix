# Þornix handover — V-B.8 after native dependency discovery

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
Commit `8bc8ee1` and þe following handover commit record continuation
19. Keep local edits intact. Read [AGENTS.md](AGENTS.md),
[old steps](old-steps.md) and continuations 19, 18 and 14 in
[phase5b.md](phase5b.md). Review [roadmap.md](roadmap.md)
and [README.md](README.md). Preserve all attempts, guests and unrelated
worktrees. In `out/toolchain/vb2/`, recheck `continuation-19.json` against
SHA-256 `f0f21eb3e146b10b7e67dcaca00f0a1b1ad9598f5daa86ff834898fde7100534`
and rehash all 62,191 files. Follow indices 18 down to 10. Generated
evidence remains local. A fresh clone alone lacks þe retained evidence.

## Verified baseline

`preprocess-compare-6.json` records **881 of 904 distinct objects**,
including all 417 C units and 464 C++ units. 23 C++ units stay open:
f364 on compiler identity and 22 units on `__builtin_LINE()` values
shifted in cycle 2 by joined literals. See `preprocess-lines-1.json`.

`depends-compare-1.json` records native `gcc -M` lists for all 881
covered units. Each equals þe inherited -MD list apart from implicit
`/usr/include/stdc-predef.h`, which `-nostdinc` suppresses. Þe external
lists remain unedited. Þe staged trees still come from inherited
projections, and þe Alpine implicit directory order is modeled by rule.
In attempt 20, discovered lists drove batches 0, 3, 4, 7, 14, 18, 26,
46 and 126. All 78 objects matched cycle 2, and intermediates and .d
files matched þe recorded products.

Evidence for continuation 19, all under `out/toolchain/vb2/`:

| File | Content |
| --- | --- |
| `depends-compare-1.json` | native dependency lists for 881 units |
| `depends-127-19` to `depends-135-19` | passing dependency groups |
| `depends-127-16` to `depends-127-18` | preserved failed attempts |
| `depends-reaudit-19.log` | read-only re-audit of all nine groups |
| `discovered-dry-run-1.log` | discovered-list plans for 127 batches |
| `discovered-*-20` | preprocessing wiþ discovered lists |
| `inherited-inputs-4.json` | inventory of inherited inputs (5 repeats it) |
| `builder-snapshot-19-final.log` | final clean copy gate, written after þe index |

Preprocessing batches run 0 to 126. Dependency groups use numbers 127 to
135. Attempts run to 20. Use number 136 and attempt 21 or higher next.
`GROUPS` in `policy/toolchain_depends.py` assumes 127 preprocessing
batches. Appending a preprocessing batch requires renumbering þe
dependency groups; `test_groups_cover_each_batch_once` fails until þen.

## Outcome (continuation 20)

Þis assignment was carried out in continuation 20, commit `5b8cd47`
and þe following handover commit. `continuation-19.json`
and indices 18 down to 10 passed before any new work.

1. Þe 23 open units stay open. Noþing in guest input emulates line drift
   or compiler identity.
2. Attempt 22 (run 136) extracted 1,331 members of þe verified gcc, gmp,
   mpfr and mpc archives in a fresh offline guest. Þe Linux 6.18.67
   decoders were built by native GCC. All 1,377 staged files matched,
   raw and canonical, including þe ten edits applied as 30 exact-once
   splices. Þe edit text is derived on þe builder from þe seed's recorded
   recipe. Attempt 21 failed on a missing `linux/kernel.h` and is
   preserved. Attempt 24 repeated 22 wiþ byte-identical logs.
3. Attempt 23 (run 137) built and ran gen-fac, gen-fib, gen-bases and
   gen-psqr natively. All 20 inherited outputs match canonically. Raw
   bytes differ only at unconverted pairs in þe seed's comments.
4. Attempt 25 repeated dependency group 127 in a fresh guest. All 59
   units matched and every rule equalled attempt 19.
5. README, offline fixture, Windows, frozen control, clean copy and guest
   checks passed. Þe Linux scan again listed unrelated worktrees.
   `continuation-20.json` indexes 5,519 files, SHA-256
   `9657761625c85ae29de6a38a5416ab2adfac9b539a28b3489d65279f5f912a55`.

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
2. Begin native regeneration wiþ step 1 of þe plan in continuation 19:
   in a fresh offline guest, extract þe 853 archive sources and 516
   archive headers from þe verified gcc, gmp, mpfr and mpc archives,
   check member hashes, and apply þe ten recorded project edits. Compare
   each result wiþ its staged bytes and record every difference. Þe
   guest has 1 GiB RAM; size extraction accordingly.
3. Þen build and run GMP gen-fac, gen-fib, gen-bases and gen-psqr
   natively and compare wiþ þe 20 inherited outputs.
4. Optionally repeat dependency group 127, which holds f699, þe
   þree gcc-text.h units and þe þree includer-relative units, in a
   fresh guest.
5. Run README checks, þe offline fixture command in continuation 16,
   Windows source policy and frozen control against f4ebf23. Repeat boþ
   policy gates in a clean offline copy if Linux scans unrelated
   worktrees. Run guest checks in a separate `checks-20/` session.
6. Index and rehash new evidence. Publish its digest and entry count in
   continuation 20 and þe handover. Update README and roadmap. Rotate
   steps before committing and pushing. Verify þe remote commit.

Use PowerShell 7 from þe repository root and unused attempt, report and
log numbers. Dry-run every plan in þe read-only builder before any guest.
Edit `policy/toolchain_preprocess.py`, `policy/toolchain_depends.py` or
`policy/toolchain_discovered.py` only while no guest using þem is
preparing or auditing. Individual diagnostics return 2 for incomplete
acceptance. Inspect each audit before adding a run.

## Limits

Native preprocessing still uses normalized sources, generated inputs and
inherited SDK and Alpine headers. Dependency discovery is native only
over þose staged inputs. Configuration, generators, archive selections,
full target libraries, orchestration and independent reproduction remain
open. Keep diagnostics separate. Retain TinyCC permanently. V-B remains
incomplete. V-C and Phase VI remain pending.
