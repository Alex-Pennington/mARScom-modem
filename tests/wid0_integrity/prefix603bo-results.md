# 603bo · The veto preserves four more correct bits in an incomplete prefix

December 30 · Sindri · P0 I20 · Preliminary [fragment check](fresh603bn-results.md#next-check-603bo).
On 30126302 the [observer](prefix603bo.py) matches waveform digest
and normalized output against order523. Both stop without EOM after
10 of 48 bytes. The first five bytes are exact on both arms.
Block 1 at symbol 3008 accounts for all 14 differing bits.

| Stage in block 1 | Stock errors | Prediction errors |
|---|---:|---:|
| First | 23 | 23 |
| Refined | 20 | 20 |
| Union trained on first | 21 | 21 |
| Union trained on refined | 18 | 18 |
| Returned | 24 | 20 |

At estimated delay −10 samples the proposal improves fit by
0.017159040405 but prediction margins at offsets −1, 0, +1 are
−0.005020754845, −0.010637007883 and −0.010522045562.
The center veto keeps the refined word. Relative to stock it fixes
nine bits and damages five (14 differences, four net corrections).
Neither prefix was exact overall. No delivery gain or new wrong.
Keep the endpoint lock. The better training word still has 18 errors.

After [603bf setup](exposed603bf-results.md) require exact counts
and margins within 0.000001.

~~~sh
python3 -B "$PYTHONPATH/prefix603bo.py" exposed603bf/probe
~~~

## Next check 603bp

Trace the first stop following block 1 on both arms. Compare a
matched +8 dB synthetic counterpart. Determine whether the receiver
breaks at a weak block, rejects a boundary or runs out of signal.
Require parity against the uninstrumented build, correct stop index
and all returned words accounted for. Never relax the stop. Await
independent partial repairs for the separate 603bn specificity gap.
