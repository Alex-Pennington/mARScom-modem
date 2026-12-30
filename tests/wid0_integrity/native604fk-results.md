# 604fk · The first-symbol failure does not explain the original wrong payload

December 30 · Sindri · P0 I01 / R03 · preliminary

[Plan](choices604fj-results.md#next-check-604fk) · [Probe](native604fk.py)
· [Tests](test_native604fk.py) · [Rate controls](rates604fj-results.md)

**Reject the proposed explanation on 4805682.** The unmodified
receiver on the original input uses no side finger for first-pass
energy at word 2 symbol 0. Its 24 wrong bits are distinct from
the 25-bit error on the forced quiet history. Only one of six
original inputs selects either implicated path there. Removing
that −1 finger leaves the exact 4902120 control unchanged.

## Native exposure

Each stock result matches the archive's payload and endpoint.
Test −3 and −1 independently and together at word 2 symbol 0.
Also remove only those side fingers which joined first-pass
energy after the current power update at the listed word. The
cutoff is computed before that update. Hold coherent selection,
tracking and the rescoring set fixed. This last test is specific
to an inspected word. It is a diagnostic using known locations.

| Seed | Examined word | Active side finger-symbol pairs | Joined after update | First → final error bits in word | Bits at EOM |
|---|---:|---:|---:|---:|---:|
| 4805682 | 2 | 2 | 1 | 14 → 24 | 296 |
| 4902120 | 2 | 41 | 0 | 0 → 0 | 352 |
| 4805188 | 9 | 2 | 1 | 21 → 17 | 464 |
| 4805350 | 9 | 15 | 7 | 4 → 0 | 456 |
| 4905515 | 9 | 0 | 0 | 21 → 23 | 432 |
| 4906171 | 9 | 8 | 2 | 0 → 0 | 432 |

On 4805682 the new finger was −1 at symbol 38. On 4805188
it was +1 at 38. Across all six inputs no tested removal changed
the first, refined or final word, any returned byte or endpoint.
Three pairs remain exact and three remain wrong. 4905515 also
has eight errors in word 8. No gain, loss, changed wrong or
new wrong. Two wrong inputs had a post-update addition at the
examined word. The third had no side finger there. This is
limited exposure, without a prevalence estimate.

## Reproduce

Use the [604fa environment](trace604fa-results.md#reproduce).
In tests/wid0_integrity compare all counts exactly. To also
verify the six original baselines, pass the extracted
[export root](lineage603-results.md) to the probe.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B native604fk.py
python3 -B -m unittest test_native604fk test_choices604fj
~~~

## Next check 604fl

Sindri · P0 I01 / R03. On original and quiet-preamble 4805682
the same target region yields 24 errors versus exact delivery.
Exchange fitted clock and effective frequency after acquisition
at the payload anchor separately and together. Verify exact
waveform suffixes, self, full payload and all earlier words,
record quality and recovery use. Require reciprocal exchange
of the actual error pattern, preserving 4902120 as a separate
exact control. If insufficient, compare the sample origin and
complex gain using the complete payload entry state.
