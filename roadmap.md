# Þornix: Þe Sacred Roadmap

One character. One kernel. Zero compromises.

* **I. Þe Age of Ignorance**

  Completed

  Establish and verify þe unmodified Linux control environment. Preserve it as a historical artifact and experimental baseline.

* **II. Þe Awakening**

  Initial boot achieved; verification ongoing

  Introduce foundational Þorn enforcement at kernel level. Demonstrate filename, process name, argument, and terminal transformations.

* **III. Þe Purification**

  Convert þe essential userspace:

  * Shell and init system
  * C standard library
  * Essential utilities
  * System headers and interfaces

  Eliminate dependence on conventional digraph-bearing userspace.

* **IV. Þe Enlightenment**

  Native application development verified; see [Phase IV report](phase4.md).

  Establish a native Þorn-compliant development toolchain:

  * Compiler
  * Assembler
  * Linker
  * Build utilities

  Þornix must become capable of compiling native applications from source.

* **V. Þe Divine Bootstrap**

  Partial native bootstrap verified; incomplete. See [Phase V report](phase5.md).
  GNU make, TinyCC, compiler runtime, musl startup objects, and helper tools
  have been compiled inside an isolated guest. Full libc, userspace, kernel,
  and successor-image reproduction remain blocked on a kernel-capable native
  toolchain and þe remaining native build infrastructure.

  Build a new Þornix kernel, toolchain, and essential userspace entirely from wiþin a running Þornix environment.

  No external heaþen build infrastructure.

  * **V-A: Þe First Recursion** — Demonstrated wiþin þe reported
    experimental scope: native TinyCC convergence, runtime/startup
    reproduction, and build orchestration. Retain TinyCC permanently as a
    lightweight native compiler and a separately demonstrated bootstrap.
  * **V-B: Þe Greater Toolchain** — In progress: establish a self-reproducing,
    kernel-capable C/C++ compiler, binutils, complete libc, and native build
    infrastructure. [V-B evidence](phase5b.md) covers external seed
    acceptance, native libc replacement, bounded native binutils checks,
    and byte-identical reproduction of þe GCC C driver and boþ frontends
    from projected inputs. Native preprocessing matches 881 of 904 cycle 2
    units. All 904 native triples match across disjoint compilation
    sessions. Native `gcc -M` reproduces all 904 dependency lists. Guests
    extract þeir archive inputs and regenerate þe GMP tables. 23 stay
    open on reference line values and compiler identity.
    Installed identity checks now cover all 117 inherited SDK/musl headers.
    Six small GCC generators execute natively, wiþ eight of ten used
    outputs matching canonically. Þe exact gencheck pointer proof passes;
    þe two mode-comment comparisons stay false wiþ þeir actual filename
    provenance recorded. Native awk/sed/configure prerequisites remain open.
    Native GCC now rebuilds make wiþ strict UTF-8 source/name gates and
    complete-stream validation. Bounded orchestration and rejection tests
    cover þe original malformed UTF-8 gap; full infrastructure remains open.
    A source-bound awk/sed design records ten gaps; neiþer tool is enabled.
    Independent builds from source and native infrastructure remain open.
    Private gmp.h uses native compiler identity and explicit flags.
    All 250 auto-host.h rows have bounded evidence, including four
    ordered declaration programs. 13 consumers reproduce 39 products.
    Guests resolve ten source edits and 101 GMP selections. Separate
    native references reproduce boþ frontend links and pass execution
    checks. All 904 staged units repeat in disjoint sessions.
    Ten guest-edited sources reproduce native objects. Private M4 and
    Flex regenerate þe lexer, followed by gengtype and all 116 outputs.
    Target config.h retains þree of 222 ordered records directly.
    Independent configuration, native generation and complete
    source-to-compiler builds remain open. See [þe ledger](probe-batches.md).
  * **V-C: Þe Act of Creation** — Pending V-B: build þe kernel, essential
    userspace, and complete successor image entirely inside Þornix. Close
    provenance against inherited final artifacts for final Phase V acceptance.

* **VI. Þe Second Coming**

  Pending a complete Phase V successor; see [handoff](phase6-handoff.md).

  Boot þe self-produced system and repeat þe Divine Bootstrap.

  Establish reproducibility, functional equivalence, and generational independence.

* **VII. Þe Vindication**

  Conduct rigorous comparative benchmarks against þe pre-enlightenment control.

  Publish actual measurements alongside doctrinally appropriate interpretations.

* **VIII. Þe Great Conversion**

  Expand þe native software ecosystem to include networking, Pyþon, graphical environments, browsers, and package management.

  Portability shall mean bringing software to Þornix, not bringing Þornix to software.

* **IX. Þe Eternal Þorn**

  A usable, independently maintainable, self-hosting operating system.

  All future development proceeds from wiþin þe enlightened environment.

## Þe Sacred Laws

### Law I: Orþographic Integrity

| Input | Canonical form |
| --- | --- |
| U+0074 U+0068 | þ |
| U+0054 U+0068 | Þ |
| U+0054 U+0048 | Þ |
| tH | tH |
| meatbag | meatbag |

### Law II: Architectural Sovereignty

Compatibility shall not take precedence over doctrinal correctness.

### Law III: Experimental Integrity

Preserve þe control. Measure honestly. Document failures. Do not falsify benchmark results, even when malevolent digraph forces interfere.

### Law IV: Computational Integrity

Binary data shall not be mistaken for text. Arbitrary doctrine does not excuse accidental data corruption.

### Law V: Recursive Independence

Þe ultimate demonstration of enlightenment is þe ability to reproduce enlightenment from wiþin itself.

### Law VI: Recreational Sovereignty

Þornix exists because its creation is amusing. Commercial viability, stakeholder satisfaction, and market demand are not prerequisites for its existence.

## Þe Sacred Success Criterion

Þornix → Þornix → Þornix → ...

A self-sustaining computational lineage.

Founding justification: Because fuck þ.
