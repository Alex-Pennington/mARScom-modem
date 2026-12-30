# 604fi · Two energy selections reproduce the wrong payload

December 30 · Sindri · P0 I01 / R03 · preliminary forced diagnostic

[Scope](fields604fh-results.md#next-check-604fi) · [Probe](paths604fi.py)
· [Tests](test_paths604fi.py) · [Input construction](masks604fe-results.md)

**On 4805682 A, substituting just the two changed first-pass
energy selections in word 2 reproduces the same 25 wrong payload
bits at the correct 296-bit end.** The earlier [16-bit and 3-bit
failures](transfer604ff-results.md) used selections recorded in
the opposite history. A power exchange instead starts from that
history's stored powers and updates them on the recipient. These
produce different choices. The native histories remain exact.

## Matched replay

A is quiet through the preamble. A+B extends that quiet interval
into the first two words. Both use the extended common suffix from
sample 18944. Exchange only stored powers entering word 2 and
derive side-finger selections before and after each update. Use
the pre-update cutoff for both. Replay the resulting sets on the
recipient with unmodified entry state. For each use, fix the entire
trajectory to either the source or the target set. Thus only the
differing positions can change. The combining set, the set used
when rescoring and the first-pass energy set vary independently.

For A, post-exchange choices differ from A's own choices before
update at symbols 0 and 2 and after update at 0 and 22. Against
A+B they differ at four and six positions respectively. All indices
are zero-based. Here are errors in the actual output bytes on A.

| Source → target selections | Source | Rescore only | Energy only | Both | All three |
|---|---:|---:|---:|---:|---:|
| A → native A+B | 0 | 0 | 16 | 16 | 16 |
| A → after power exchange | 0 | 0 | 25 | 25 | 25 |
| Native A+B → after power exchange | 16 | 16 | 13 | 25 | 25 |

Adding or removing the combining change leaves each entry unchanged.
In row two, energy alone also reproduces the exact first, refined
and final word patterns. In row three this requires energy and
rescoring together. In the opposite direction, native A's rescoring
selection induces three errors in A+B. The power-derived selections
preserve exact delivery. All configurations on separate 4902120
remain exact at bit 352, despite differing energy selections.

The probe verifies trial bytes against wire-order decisions,
matching earlier words, unchanged flat controls and endpoints.
The two histories per seed are dependent. These forced changes
show a mechanism on an exact control. They do not measure the
incidence of naturally occurring errors or establish a mitigation.

## Reproduce

Use the [604fa environment](trace604fa-results.md#reproduce).
In tests/wid0_integrity compare all positions and counts exactly.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B paths604fi.py
python3 -B -m unittest test_paths604fi
~~~

## Next check 604fj

Sindri · P0 I01 / R03. Test the two energy changes singly and
jointly against fixed native combining and rescoring. Identify
each finger, verify the full 25-bit pattern and require restoration
on removing a necessary choice. Include the reverse direction
and both histories of exact 4902120. Test natural exposure on
unmodified wrong and exact inputs separately before generalizing.
