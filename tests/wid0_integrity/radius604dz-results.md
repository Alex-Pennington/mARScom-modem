# 604dz · Both union leaders repeat an 18-bit error

December 30, 2026 · Sindri · P0 I01 / I04 · preliminary

**Reject the radius warning.** In the disjoint −1 dB check,
4802704/3 is wrong by 18 bits. Both union leaders equal stock.
The message goes unflagged. At 4903364/0 the stock word has 17
errors, the two leaders have 22 and zero, and the warning fires.
No disagreement threshold can flag an identical pair through a
positive distance. Do not use agreement to validate a payload.

[Plan](silent604dy-results.md#next-check-604dz) · [observer](radius604dz.py)
· [test](test_radius604dz.py). Flag if either distance to stock
exceeds two bits, chosen after the two-bit 604dx false warning.
Message columns refer only to damage in the non-recovery words
under test. Exclude all marker blocks.

| Set | Damaged flagged | Exact flagged | Damaged messages flagged | Exact messages flagged |
|---|---:|---:|---:|---:|
| 604dx reused subset | 1/1 | 0/33 | 1/1 | 0/4 |
| 604dy reused | 5/5 | 0/36 | 4/4 | 0/4 |
| Disjoint −1 dB | 1/2 | 0/26 | 1/2 | 0/2 |

The −1 dB inputs have 9, 9, 4 and 6 complete words in frozen
order. All stock payload and checked endpoint comparisons passed.
Zero recovery calls. Local x86_64 with source draw order. No change
to receiver output and no estimate of general detection rates.

## Reproduce

Use X and B through [604dy](silent604dy-results.md#reproduce) plus the
saved [604dv](consensus604dv-results.md#reproduce) and
[604dw](bypass604dw-results.md#reproduce) comparisons. Match exactly.

~~~sh
P=tests/wid0_integrity
OPENBLAS_NUM_THREADS=1 python3 -B "$P/radius604dz.py" "$X" "$B"
(cd "$P" && python3 -B -m unittest test_radius604dz)
~~~

## Next check 604ea

Sindri, I01 / I04. Use the cached 28 disjoint words. Compare
observed and union finger masks and encoded training changes.
On the two wrong blocks, enumerate the four 1,536-word lists
from original and union masks with first and refined training.
Grade reference availability and soft rank. As a diagnostic upper
check, use reference labels for training separately. Determine
whether 4802704/3 agreement is simply identical inputs. Require
at least one distinct blind proposal that contains truth before
any ranking study. No substitution or reference-derived warning.
