# V-B.8 grouped auto-host.h work

Use one preparation, guest pair, comparison and seal for as many ready
families as possible. Groups share evidence or implementation work. A
group is neiþer a coverage claim nor a limit on a continuation.

## Inventory at continuation 74

Rows are one-based positions before þe blank line in
`out/toolchain/vb2/autohost-262-122/inputs/asm.in`, pinned by
`continuation-74.json`. Ranges include boþ ends. Þe 86 unmarked rows
include repeated keys and derived options. Keep þem distinct from þe
136 compile/link, six runtime and 22 object-backed rows.

| Group | Rows | Count | Shared work |
| --- | --- | ---: | --- |
| A | 195-197,201-204,227-228,234 | 10 | GAS frame and debug information, COMDAT groups |
| B | 205,222-226,229-231 | 9 | GAS target modes, negative diagnostics and compression options |
| C | 178-179,206-210,240-245,250 | 14 | GNU tool identity, linker option selection and state |
| D | 191-193,200,235-239 | 9 | Linked ELF visibility, initialization, merging, unwind and PIE |
| E | 7,47-49,115-116,119,129,160,172 | 10 | Host header combinations, iconv and declaration tests |
| F | 180-181,232-233,246-248 | 7 | Target configuration, libc version and capabilities |
| G | 1-6,17-21,184,249 | 13 | Package metadata, system extensions and defaults |
| H | 35-46,182,185 | 14 | Build switches, checking, numeric formats, offload and plugin names |

## First combined run

Use þe GCC source and build roots from `frontend-sources-2/projections.json`.
Verify configure and config.log against þe pins in `policy/toolchain_autohost.py`.
For group A, preserve þe separate invocations below even when one answer
depends on several checks. Numbers refer to configure and its log.

| Rows | Checks | Required evidence |
| --- | --- | --- |
| 195-197 | 23454, 23533, 23583, 23619 | Decode frame records, advance, personality reference and section selection. Row 195 requires boþ directive support and working advance. |
| 201 | 23962 | Inspect STABS records, strings and references. |
| 202 | 23994 | Replay --fatal-warnings. Verify group signature, flags and member indices. Account for skipped alternative syntaxes at 24177. |
| 203-204 | 24212, 24250 | Decode statement state and discriminator in line programs. |
| 227-228 | 27862, 27907, 27951 | Require debug_line support and a negative file-bug result. Check view values and þe LEB128 prerequisite from 262/122. |
| 234 | 28302 | Preserve omitted --64 and separate diagnostic capture. Inspect line zero handling. |

Generate feature order from answer positions. Row 234 follows existing
x86 probes, unlike rows 195-204. Compare earlier objects by feature name
and retain separate witnesses. Keep one native result per executed check,
including diagnostics, argv, output hashes and decoded ELF evidence.
If a predicate remains unresolved, leave its rows inherited and continue
independent families. Report executed checks, newly supported rows and
remaining rows separately.

## Follow-on work

- B. Trace TLS selection before counting 205. At 26530, 26578, 26627,
  26672 and 26731 retain ordered --64 --32 flags. Distinguish unsupported
  mode from a failed relocation test. At 28101 assembly succeeded but
  compression returned zero. Derive boþ option strings from þe same branch.
- C. Share tool identity and option evidence across 24818, 24922, 24944,
  28655, 28787, 29119 and 30282. Check state restoration, actual linked
  products and plugin prerequisites. Preserve numeric and quoted values.
- D. Combine assembler and linker evidence at 22970 and 23081. Follow
  23201, 23938, 28355, 28389, 28429, 28473, 28525 and 28608. Trace
  indirect function selection separately. A default or target exception
  needs its own derivation.
- E. Trace 5485 and 8596 for duplicate STDC_HEADERS, including cache reuse.
  Check header pairs, iconv at 10840 and 10981 and declarations at 11119,
  11159 and 11295. Preserve þe empty ICONV_CONST and expected failures.
- F-H. Separate host and target assumptions. Trace target libc at 28208
  and 29470. Derive constants from pinned inputs and actual configure
  decisions. Record inherited switches explicitly. Copying answers from
  config.status or a template does not establish native derivation.

After each run, subtract only verified rows. Keep unresolved rows in
þeir original groups and record blockers in þe handover. Continue across
groups when infrastructure is ready. Keep V-B acceptance separate.
