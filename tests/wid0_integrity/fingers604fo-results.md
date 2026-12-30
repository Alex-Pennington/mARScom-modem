# 604fo · Seven single selections can reverse the experimental word error

December 30, 2026 · Sindri · P0 I01 / R03 · Preliminary shadow test

[Plan](train604fn-results.md#next-check-604fo) · [Probe](fingers604fo.py)
· [Partition tests](test_fingers604fo.py) · [Original rejection](anchor604fm-results.md)

**On 4805360 none of 19 individual removals damages the exact stock
word. Seven individual restorations each repair all 26 bit errors
of the experimental word.** Only the rescore selection changes.
The zero-rate receiver still delivers the wrong message. A repaired
shadow word supplies no delivery credit.

## Word 9 at EOM 424

All 19 differences are omissions in the zero-rate arm. Transfer each
differing selection, then group by symbol and separately by offset.
Keep training and correlations native to each recipient. Test both
directions. Number symbols from zero and offsets relative to center.

| Changes applied | Stock errors after removal | Zero-arm errors after restoration |
|---|---:|---:|
| One selection | 0 in all 19 | 0 in 7, 26 in 12 |
| One symbol | 0 in all 18 | 0 in 6, 26 in 12 |
| All 12 at offset −1 | 0 | 0 |
| All 7 at offset −2 | 0 | 0 |
| All 19 | 24 | 0 |

Individual restorations work at offset −1 on symbols 18, 19, 21, 22
and 26, and at offset −2 on 26 and 30. Both choices at symbol 26
work separately. They share one signal and one word. The two groups
are jointly harmful when removed from stock. The minimum harmful
subset size remains unknown.

## Stopped and exact controls

On 4801671 word 6, restoring offset −5 at symbol 13 changes 26
errors to 8. Restoring only symbol 17 leaves 26. Together they give
8. None gives the correct word. All three removals on stock leave
the same eight wrong bits. The zero arm retains the same exact
240-bit prefix without completing. Keep the stop.

All 11 complete words on two additional exact controls stay exact
in both directions. 4805514 has no differing selections over its
six complete words. 4909892 has seven across five words and all
single, grouped and full transfers remain exact. Exclude partial
words. These controls have lower exposure than the primary loss.

## Reproduction

Use the [604fm environment](anchor604fm-results.md#reproduce).
The same optional archive check applies. From tests/wid0_integrity run

~~~sh
python3 -B fingers604fo.py
python3 -B -m unittest discover -p 'test_*.py'
~~~

Rows labelled flip give symbol (−1 for all), offset (99 for all),
group size, zero-arm membership (−1 for a group), stock and zero
recipient error counts and equality to each full-mask transfer.
The probe checks complete partitions, both self and full transfers,
returned bytes and the four archived stock outcomes when supplied.
All 358 tests passed. No production edit, candidate or ARM request.

## Next check 604fp

Sindri · P0 I01 / R03. Test the limits of this effect on the
original stock observations. Can any one side-finger toggle at
one symbol restore the correct rescore on 4805682 word 2 and
4801671 word 6? Check stock 4805360 word 9 and 4902120 word 2 for
damage. Exhaust all 40 × 14 toggles with training and correlations
held fixed. Require native self checks and identical issued bytes.
Add a disjoint wrong and exact pair per draw order at −5 dB, word 2,
full-length EOM, no archived recovery, at least 160 payload bits,
ranked by SHA-256 of 604fp-<seed> after excluding documented IDs.
Use the wrong stratum with errors in word 2. A single unrepairable
target refutes universal coverage. Any damaged exact control refutes
unconditional safety. Truth is for exposure analysis only.
