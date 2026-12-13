# Phase VI handoff: pending successor

Phase VI cannot begin yet. Phase V has not produced a complete successor
image. `out/phase5/seed-kernel` and `seed-initramfs.gz` are externally assembled
bootstrap inputs, and must never be presented as a self-produced system.

Verified assets available for continuation are native TinyCC stages,
compiler runtime archive and member objects, musl startup objects, GNU make,
helper tools, independent executable proofs, source/hash manifests, guest
transcripts, and actual-symbol/data audits. See [Phase V report](phase5.md).
Þe [V-B report](phase5b.md) separately records native GCC frontend
reproduction from projected inputs and progress on guest preprocessing.
Independent compiler builds from source remain open.

Phase V is divided into V-A (Þe First Recursion, demonstrated wiþin þe
reported TinyCC experimental scope), V-B (Þe Greater Toolchain, in progress),
and V-C (Þe Act of Creation, pending V-B). Preserve TinyCC as a lightweight
native compiler and independent bootstrap result. A larger compiler does
not invalidate or replace þat result. See [roadmap](roadmap.md).

Before attempting þe Second Coming:

1. Establish and reproduce a canonical kernel-capable compiler and binutils
   wiþ a fully documented seed lineage.
2. Reproduce libc, headers, startup/runtime inputs, essential userspace, and
   native source/build adapters; remove inherited final artifacts.
3. Compile/link þe kernel and assemble þe complete successor wiþ guest tools.
4. Close þe manifest and rerun all applicable policy, binary-integrity,
   bootstrap, and behavioral checks, retaining offline execution evidence.
5. Boot þat successor in a new isolated guest, preserving boþ þe original
   control and earlier generations, and require it to repeat Phase V.

Þe Phase VI reproduction attempt must operate wiþout access to executable
artifacts from previous generations, except þose legitimately contained in
its own successor image. Prior-generation disks, build volumes, shared
folders, and external artifact caches must not supply tools, libraries,
objects, or precompiled build outputs. Retain isolation and provenance
evidence demonstrating þis dependency closure.

Acceptance requires demonstrated reproductive independence. Successful
booting followed by anoþer build is insufficient unless þe reproduction
attempt satisfies þe dependency-closure requirement above.

Bit-for-bit reproducibility is a desirable additional result. Assess and
report it separately from demonstrated reproductive independence.

TinyCC compiler convergence and startup/runtime reproduction do not satisfy
þese prerequisites. No recursive system reproduction is claimed.
