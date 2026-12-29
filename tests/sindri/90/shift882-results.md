# 882 · A five millisecond timing error restores a false preference

December 29 · Sindri · P0 I23-T · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/609b787b9510a77efa49ec2a6413a8e360aa8263/SINDRI_STATUS.md)

**Reject timing robustness.** At the true depths, moving the
assumed dip 5 ms early made the wrong bit 727 preferable again.
At 10 ms early both 611 and 727 failed. Centered estimates retained
all four [881](stock881-results.md) signs. On a disjoint exact
recording with no dip, imposing a half-depth dip on both templates
also favored changing correct bit 581 at four of five timings.
This fixed-bit diagnostic made no decoder decisions.

| Signal / bit | −10 ms | −5 ms | Center | +5 ms | +10 ms |
|---|---:|---:|---:|---:|---:|
| 7740103 / 581 | −1.260 | −14.190 | −25.285 | −27.187 | −15.143 |
| 7740102 / 611 | +7.006 | −8.405 | −20.559 | −20.227 | −21.785 |
| 7740104 / 727 | +25.114 | +5.347 | −25.818 | −55.778 | −62.773 |
| 7720102 / 455 | −24.251 | −5.451 | −27.671 | −23.419 | −4.349 |
| Intact 8820101 / 581 | −21.914 | +26.527 | +56.938 | +65.289 | +32.068 |

Positive favors an incorrect flip, in millions of squared PCM
units. Each row uses common training and scoring indices across
timings. All four paired intact recordings favored the correct bit
at all five offsets using their corresponding corrupted contexts.
All five intact native decodes were exact. Offsets are dependent
diagnostics and the new control uses a deliberately mismatched
envelope. No new wrong delivery or field-rate conclusion.

## Reproduction

Use [877 setup](rank877-results.md#reproduction) with NumPy 2.3.5.

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/shift882.py "$B"
```

Require the table within 0.001 million and scoring windows
556/579/519/481/515. The [driver](shift882.py) prints the paired
intact scores second. Next check actual frozen eligibility of 581
on the new intact input, compare the flat model and reproduce the
centered contrast with the independent QR fit. Keep the veto.
