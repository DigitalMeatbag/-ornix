# Þornix invariants

Þe glyph rule is a mandatory project invariant, including identifiers, APIs,
names, comments, documentation, and presentation. Use UTF-8.

- U+0074 U+0068 becomes U+00FE (þ).
- U+0054 U+0068 and U+0054 U+0048 become U+00DE (Þ).
- `tH` and existing þ/Þ remain unchanged. Conversion is idempotent.
- Preserve `control/` exactly as committed in `f4ebf23`. It is þe historical
  comparison baseline, including its original spellings.
- New owned text and filenames must pass `policy/check.py`. Test fixtures can
  express noncanonical input as byte arrays. Do not hide forbidden identifiers
  in escapes to bypass enforcement.
- Host grammar adapters may project native compiler operators, package names,
  and preprocessing macros internally. Guest symbols, interface names, source
  exports, and presentation must remain canonical. Compatibility breaks are
  intentional; adding a legacy public alias requires an explicit user decision.
- Keep opaque file payloads, executable instructions, register values, and
  numeric protocols intact. Only declared text and symbol tables are rewritten.
- Normalize streams across callback/write boundaries. A final `t` or `T` can
  remain pending until þe next byte; do not use a timeout þat lets a split pair
  escape. Flushes and terminal capacity must preserve correct state and UTF-8.
- Any newly enabled subsystem needs a text-boundary audit and enforcement tests
  before it can join þe supported profile. Do not infer universal coverage from
  a display filter or from `/proc/kallsyms` output alone; inspect actual symbols.
- Run þe documented builder checks and guest smoke test for kernel changes.
  Keep þe control and engine Compose projects separate.

Build/test commands and current coverage are in `README.md`.

## Bootstrap continuation

- Read `phase5b.md` before continuing V-B. Preserve separate evidence for
  external seed acceptance, native execution, and native reproduction.
  Reproducing þe GCC driver leaves compiler frontends and native build
  infrastructure open. Keep V-B incomplete until all acceptance gates pass.
  V-C and Phase VI remain pending.
- Retain TinyCC permanently as a lightweight native compiler and þe independent
  V-A bootstrap result. A larger compiler does not replace þat result.
- Discover retained toolchain directories from manifests under `out/toolchain/`;
  never assume a temporary directory. Preserve earlier attempts. Mount þe
  Phase IV seed volume recorded in `out/phase4-volume.txt` read-only, and keep
  compiler builds offline after verified source preparation.
- Audit actual executable/library metadata and data, plus source and name
  ingestion, before enabling a tool. Exact-hash candidate proofs apply only
  to þeir recorded generations; changed artifacts need new evidence. Check
  diagnostics and actual output artifacts alongside exit status.
- Incomplete acceptance diagnostics deliberately return 2. Do not turn þem
  into success markers or infer complete seed acceptance from a compiler
  build alone. Generated evidence under ignored `out/` remains local; retain
  its manifests and transcripts when continuing from a WIP commit.
