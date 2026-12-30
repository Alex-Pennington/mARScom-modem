# 604ij · Single training digits expose 26 sensitive positions

December 30 · Sindri · P0 I01 / R03 · preliminary.

**Reject universal single-digit fragility.** On 40126412/8, raw
rescoring still returned the exact word after 23 of 120 individual
digit substitutions. At 26 of the 40 positions, every alternative
lost the correct raw output. Neither the full nor half phase view
produced a correct word on any substitution. This distinguishes
single-digit sensitivity from the complete loss under the
[ten-digit changes](edits604ii-results.md) induced by each bit edit.

[Plan](edits604ii-results.md#next-check-604ij) ·
[observer](symbols604ij.py) · [checks](test_symbols604ij.py).
At each anchor change one encoded training digit by XOR with
1, 2 or 3 where it contributes to neighboring gain estimates.
Leave the scored observations intact. These artificial labels may
be invalid codewords. They do not enter the proposal list or any
actual decision. Counts are conditional on anchors chosen for an
exact raw rescore. No population, reliability or gain estimate.

| Seed / word | Exact full | Half | Raw | Full and raw | Positions with 0 / 1 / 2 / 3 raw survivors |
|---|---:|---:|---:|---:|---|
| 40126412 / 8 | 0 | 0 | 23 | 0 | 26 / 7 / 5 / 2 |
| 40126433 / 2 | 42 | 47 | 49 | 36 | 17 / 7 / 6 / 10 |
| 40126433 / 5 | 18 | 49 | 91 | 17 | 2 / 6 / 11 / 21 |
| 4808118 / 3 | 93 | 120 | 120 | 93 | 0 / 0 / 0 / 40 |
| 4909261 / 4 | 111 | 116 | 117 | 110 | 0 / 1 / 1 / 38 |

The zero-survivor positions on 12/8 are 0, 3–5, 7, 10–11,
13–14, 16–18, 20–23, 25, 27, 29, 31–37. Neither disjoint
exact control had any such position. Each waveform hash, both
normalized returns and all original trace lines matched 604if.
See [604hy setup](stages604hy-results.md#reproduction) and run
in tests/wid0_integrity.

~~~sh
python3 -B -m unittest test_symbols604ij test_edits604ii
python3 -B symbols604ij.py
~~~

## Next check 604ik

Sindri · P0 I01 / R03. Does failure under any single digit
predict failure under the complete ten-digit bit edit? Use only
stored 604ii and 604ij observations. Encode each of the 40
one-bit differences and match the ten positions and XOR masks
to the individual interventions. Count missed failures and
false alarms for all five anchors. Reject the rule on either
kind of mismatch. Keep even a perfect retrospective match
separate from an operational detector.
