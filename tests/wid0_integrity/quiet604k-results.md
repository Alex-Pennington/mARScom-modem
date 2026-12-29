# 604k · The 17 errors at +8 dB depend on the additive noise draw

December 29 · Sindri · P0 I03 / I01 · preliminary. [604j](redraw604j-results.md)
held channel and payload fixed. Its +8 dB error in word 9 of 4804433
disappears when using the original noise stream at +8 dB or removing
additive noise. Both interventions also recover 4800410. Both messages
had missed EOM with stream 60410 at −3 dB.

| Seed | Original noise at +8 dB | No additive noise | First EOM bit in both |
|---|---|---|---:|
| 4804433 | Exact | Exact | 432 |
| 4800410 | Exact | Exact | 272 |

All four first and refined payloads had zero bit errors, as did stock
deliveries. No recovery calls. Both pipeline arms returned exact
bytes at the correct endpoint. Noise-free retains both fading paths,
clock and carrier settings. This comparison does not identify where
the noise matters. The altered condition could change early tracking.

From [604j scratch](redraw604j-results.md#reproduce) run
`OPENBLAS_NUM_THREADS=1 python3 -B "$PYTHONPATH/quiet604k.py" "$PWD/wid0-exports"`.
[Driver](quiet604k.py) verifies both normalized outputs and waveform
digest against order523 replay. Require the exact table.

## Next diagnostic 604l

On 4804433 at +8 dB swap only the nominal 5120-sample window of
zero-based word 9 between streams 1 and 60410 before band filtering.
Advance both draws each sample. Test both directions. Require exact
with stream 1 inside and the same wrong bytes with 60410 inside
before attributing the failure to that window alone. Compare each
against the full stream controls with first and refined bits, EOM
and recovery calls. If attribution fails split earlier history
from later samples. This intervention tests mechanism only.
