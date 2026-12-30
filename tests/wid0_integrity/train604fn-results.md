# 604fn · Second-pass finger indices separates the new wrong from the gain

December 30, 2026 · Sindri · P0 I01 / R03 / R05 · Preliminary diagnosis

[Plan and paired screen](anchor604fm-results.md#next-check-604fn) ·
[Observer](train604fn.py) · [Checks](test_train604fn.py) ·
[Decoder](../../third_party/m110-modem/src/m110d/appd_walsh.h)

**Reject first-pass training as a sufficient explanation.** In the
4805360 loss, all four rescored words using stock selections are exact.
All four using zero-deviation selections are wrong. The opposite
4805682 gain has a different mechanism. With stock correlations and
stock training it stays wrong under either selection. Replacing either
training or correlations alone restores the correct word.

## Eight ways to rescore each word

Use the same audio at the stock and zero-deviation rates. Independently
substitute the zero arm's first-pass training bits (T), selected path
mask (M) and phase-referenced correlations (C). Recompute only the
second pass. Cells count erroneous bits in one 40-bit word indexed
from zero. The mask difference counts symbol and finger pairs.

| Seed · word | Mask difference | Stock | T | M | TM | C | TC | MC | TMC |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 4805360 · 9 | 19 | 0 | 0 | 24 | 26 | 0 | 0 | 7 | 26 |
| 4805682 · 2 | 1 | 24 | 0 | 24 | 0 | 0 | 0 | 0 | 0 |
| 4801671 · 6 | 2 | 8 | 8 | 8 | 26 | 0 | 8 | 0 | 26 |
| 4902120 · 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 4906171 · 9 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

On 4805360 changing the mask alone reproduces failure but changes
the error pattern. TM reproduces all 26 erroneous bits. Reversing
just M under zero conditions restores the word. On 4805682 the
zero arm's first pass has 22 errors compared with stock's 14.
Its better training outcome cannot be explained by fewer bit errors.

**December 30 clarification · [604fq](timing604fq-results.md).**
M selects indices relative to the recipient timing. A fixed index
samples different positions across arms. Only the recipient's
own symbol is masked. The neighbouring gain calculation uses all
its training neighbours regardless of their individual mask bits.
The exchange isolates a second-pass dependency. Physical paths,
upstream tracking and training are coupled in the complete receiver.
The observed equality classes at word 9 in column order are
0, 0, 2, 3, 0, 0, 6, 3 (first occurrence, zero based). The new
trace asserts that TM and TMC are byte-identical.

## Same stop, different latent words

For 4801671, both experimental arms retain exactly the first 240
bits. Both stop on word 6 when quality falls below 0.25 and first
and refined words disagree. The distinction is visible only before
the release check.

| Arm | Mean correlation | First errors | Refined errors | Actual delivery |
|---|---:|---:|---:|---|
| Stock | 0.2501575 | 18 | 8 | Wrong at EOM 360 |
| Half | 0.2420501 | 18 | 0 | Incomplete |
| Zero | 0.2352531 | 23 | 26 | Incomplete |

The same guard withholds an exact word and a severely corrupted
one. The half arm supplies no evidence for an exact suffix. Keep
the guard intact. All three affected words have a losing alternate
boundary check in all arms. No recovery path is entered there.

## Reproduction and limits

Use the [604fm environment](anchor604fm-results.md#reproduce).
Run in tests/wid0_integrity. The same optional archive and exclusion
arguments also apply to the observer.

~~~sh
python3 -B -m unittest test_anchor604fm test_train604fn
python3 -B train604fn.py
~~~

All eight tests passed. The probe uses the original rescore source
in a temporary build. Both self endpoints matched word for word on
every common decoded block. Reconstructed returned bytes, reviewed
payload distances, matched all five stock archive outcomes and
reproduced the 604fm gain, loss and stops. The half rate is traced
only. Shadow words never enter delivery. These selected cases
identify within-word effects, with no independent gain or safety
estimate. Both receiver-wide rate changes remain rejected.

## Next check 604fo

Sindri · P0 I01 / R03. Test whether flipping any one of the 19
rescore selections alone is sufficient to lose the stock word on
4805360 or restore the zero word. Test symbol and finger groups
separately. Check the two-selection interaction on 4801671 with
the guard intact. Use 4805514 and 4909892 as separate exact
controls across all complete payload words. Demand exact self and
full-mask matches, identical incoming decisions and unmodified
outputs. Report failures and controls separately. No release changes.
