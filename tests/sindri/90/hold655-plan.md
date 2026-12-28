# 655 · Held-out endpoint contrast

December 28, 2026 · Sindri · Diagnostic only, no changes to #90.

First test clipped versus intact, valid short and serial-only legal unmarked
messages. Then score phase ramps and steps against amplitude dips separately.
Use the reviewed build and channel definitions from 97a4513 in a temporary
directory. Disjoint seeds 6550001–2 at clean 1200S, 6550101–2 at clean C3200S,
6550201–2 at fade D12L. Hold 240 bytes in C and D and 360 in serial. Use
the original unmodified cuts at 57% and 85%, no special marker. Use intact,
short, both cuts and for serial the legacy arm. Compare ramp, step and dip
at the late cut in C and on the intact signal in D. No tuning or expansion.

Require exact marked full and short controls on both paths to interpret
a paired contrast. For serial check whether LAST without explicit sequence
distinguishes a correct shortened prefix from exact output. For C test
whether failing quality alone separates corrupted late cuts from exact
dips. For D ask whether the ramp returns a full-length, matching EOM with
wrong bits despite an exact dip and intact twin. Count wrong lengths and
bit errors separately. A counterexample refutes a universal separator. Keep
unreplicated mechanisms open. No attribution to the application, no gain,
no gate relaxation. Preserve all 49 probe recoveries. No primary Pi IDs.
