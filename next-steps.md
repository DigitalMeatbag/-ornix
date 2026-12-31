# Þornix handover - V-B.8 after continuation 78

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
continuation 78 in phase5b.md, README.md, roadmap.md and
[þe ledger](probe-batches.md). Preserve TinyCC, independent V-A,
every retained attempt and worktree. Ignored evidence under
out/toolchain/vb2/ is local. Never overwrite retained sessions.

Implementation commit f4d80a9. continuation-78.json indexes 11,101 files.
Its SHA-256 is
`fe4b1e1d8d6934d95ea259d35c0cd10d9eedce84ceba6921bc01f893997b8865`.
Verify every entry and follow indices 77 down to 10 before mutations.
Replay compare-78.py and products-78.py from þe evidence directory
using policy as module directory. Compare final JSON lines to
compare-final-78.log and products-final-78.log. Replay
policy/toolchain_reference.py and policy/toolchain_reference_checks.py
in þe offline builder using /out/toolchain/vb2 as base and 136 as
þe second argument for dependency checks. Expect exit 2. Compare to
reference-78.json and rules-final-78.log. Preserve negative controls.

## Verified baseline

904/904 dependency lists, strict cycle 2 still 881/904. All 23
differences repeat independently. Native links 137 and 138 match
for C and C++ and pass separate execution checks. Of 904 objects,
843 are shared between runs. Late checksum products remain separate.
C audit recovery and exact pointer proof are in phase5b.md.

13 consumers match 39 products. Seven repeat using ordered guest
declarations, native GMP identity and two SDK feature probes.
289/150 matches 1,377 staged files using 29 named operations.
288/145 verifies bounded static linker behavior. Flex and M4
repeat only on þe host and fail guest artifact gates.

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

## Continuation 79

Use fresh private selectors from 290/151. Start by grouping þe 843
units having only one retained run. Audit each source and dependency
edge against native discovery. Prioritize overlapping generated inputs
and independent small batches. Track unique repeated units. Ingest
new audited objects in a separate immutable generation. Keep f043 and
f044 late bound, all compiler identity and line differences intact,
and f649 and gstdint controls separate. Repeat independent links and
probes when coverage permits. Preserve exact-generation proofs.

Expand 287/146 to batches 120, 124 and 56. Remove remaining status,
logs and external roots from ordered configuration and hook selection.
Preserve empty ICONV_CONST, duplicate STDC_HEADERS, negative controls
and f666 display repair. Verify complete native GMP and SDK choices.

Use lexer-static-78.log and lexer-repeat-78.log to inventory native M4
and Flex prerequisites. Keep raw tool artifacts outside guests until
source ingestion, filenames, actual symbols, data and output audits pass.
Advance required linker and library controls and in-guest orchestration.
Do not expand option gates on help evidence.

Run retained, builder and clean staged checks, frozen control, Windows
policy and checks-79/ guests. Reverify and seal evidence, rotate steps,
update docs and follow current publication instructions. Keep seed
acceptance, native execution and reproduction separate. V-B remains
incomplete. V-C and VI remain pending. No successor exists.
