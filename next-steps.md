# Þornix handover - V-B.8 after continuation 79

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
continuation 79 in phase5b.md, README.md, roadmap.md and
[þe ledger](probe-batches.md). Preserve TinyCC, independent V-A,
all attempts and worktrees. Keep seed acceptance, private execution
and reproduction separate. No successor exists.

Implementation eae0de7. Under out/toolchain/vb2/, continuation-79.json
indexes 24,057 files. Its SHA-256 is
`3a81f11ba42a1bcead6d02ae6d801a7de59457c0c771ec767ba605ddf760b361`.
Verify every entry and follow continuation-78.json down to 10 before
mutations. Expect 207,167 entries including repeated index references.
Use recheck-79.py for 78 down to 10. Do not rerun seal-79.py to
discover new evidence. It records only continuation 79.

Replay compare-79.py, products-79.py and metrics-79.py from þe evidence
directory using policy as module directory. Compare final JSON records
to corresponding *-final-79.log files. Recreate reference-79.json using
policy/toolchain_generation.py from þe repository root and
out/toolchain/vb2 as argument. Expect exit 2. Compare JSON and retain
þe exact original serialization. See replay-final-79.log,
auditcache-final-79.log and phase5b.md for per-session replay.
Use read-only seed and work volumes and offline builder after source
preparation. Keep every failed attempt, including earlier test logs.

## Verified boundary

All 904 units repeat across 136 and 145 disjoint sessions using staged
inputs. 307 retained repetitions qualified. 536 fresh units plus five
overlap repairs passed native product checks. Strict cycle 2 stays
881/904. Keep all 23 differences, f043 and f044 late checksums, f649
and gstdint.h controls separate. Links 157 and 162 match 78 for C and
C++ including exact binary proofs and separate execution checks.
Preserve source locations, diagnostics, actual ELF and all returned
files. Rebuild changed generations and renew proofs.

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

## Continuation 80 — remove external build inputs

Use fresh private selectors from 354/165 after checking existing
attempts. Prioritize clean source-to-compiler progress. Avoid redoing
unchanged compilations. Use independent guests concurrently where
memory permits. Keep compression private to pinned helper generations.
Verify every cache entry. Reuse no verdict as a second session.

1. Carry 353/161 and 164 into a separate guest-local source generation.
   Nine edited members now name /src/repro/gcc-text.h. Verify real
   consumer dependencies, line effects and objects before relinking.
   Derive hook serialization and archive selection in-guest, retaining
   289/150, all ten edits, f666 and GMP popcount controls.
2. Bind 350/159 and 163 to ordered consumer batches 120, 124, 31 and
   56 against products-final-79.log. Verify all actual dependency names
   and producer identities. Derive target config.h, long double and
   remaining GMP and SDK settings. Move ordered host choices off
   config.status, logs and external roots. Keep duplicate STDC_HEADERS,
   empty ICONV_CONST, ABI alternatives and rejection evidence.
3. Use lexer-inventory-first-79.json and pinned upstream archives to
   bootstrap M4 prerequisites, Flex stages and lexer.c. Retain missing
   M4 and filename controls. Keep unapproved artifacts outside guests.
   Extend linker and library controls using actual required commands.
   Keep unproved flags closed. Advance guest orchestration and reject
   undeclared inputs before claiming clean independent reproduction.

Run retained fixtures, builder and clean staged suites, Windows policy,
frozen control and isolated checks-80/ guests. Include Git metadata
read-only in clean exports for clone tests. Reverify, seal, rotate
steps and follow current publication instructions. V-B remains
incomplete. V-C and VI remain pending.
