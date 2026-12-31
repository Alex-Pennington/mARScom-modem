# 606 · Three wrong payloads with correct end markers

December 31 · Sindri · P0 I01 / I20 · cycle 1 · preliminary offline.
[Protocol](https://github.com/Alex-Pennington/mARScom-modem/blob/d8649dc3379d15175554d4d04e3c96fc5246cf28/tests/wid0_integrity/final605-results.md#606--frozen-next-check)
· [driver](interior606.py) · [shared checks](final605.py) · [tests](test_interior606.py)

**Reject the interior rollback for advancement.** Stock and trial
gave 31/36 exact (86.11%), 3/36 wrong and 2/36 incomplete. No exact
gains or losses, no wrongs prevented, introduced or changed. No
changed markers or fragments. Neither arm delivered on four noise
controls. No successful interior replacement was exposed. Zero
paired discordances cannot establish a benefit or integrity bound.

| Second-word attenuation and path spacing | Both exact | Both wrong | Both incomplete | Stock / trial thread CPU s |
|---|---:|---:|---:|---:|
| 18 dB, 0.5 ms | 4 | 2 | 2 | 3.268 / 3.586 |
| 18 dB, 2 ms | 7 | 1 | 0 | 3.815 / 3.788 |
| Matched, no dip | 16 | 0 | 0 | 6.289 / 6.355 |
| Clean | 4 | 0 | 0 | 1.376 / 1.406 |
| Noise | — | 0 | 4 | 1.614 / 1.596 |

The 40 audio hashes differ from one another and from all 40 in 605.
Within this pilot, 16 seed pairs reuse payload and channel settings
across the two fade conditions. Thread CPU for all 40 was 16.362
vs 16.731 s (+2.26%, one instrumented pass). No speed or fixed-rate
dB conclusion. Path groups have different seeds. No ARM submission
or production change.

## Diagnosis

The three wrong deliveries differ from truth only in bytes 6–10.
All have valid WID and the expected end. Neither 26123201 (17 bit
errors) nor 26123202 (19) called recovery, so even a perfect review
of its replacements would miss both. 26123213 (26) had the sole
replacement. None of the three timings supported reversal on both
symbol sets. 26123209 called recovery but kept its exact payload.
Both incomplete cases (26123203 and 26123204) stopped after five
correct bytes. No proposal to release fragments.

After building order523 in the [605 instructions](final605-results.md#reproduction),
run in the same private directory at this revision on Linux x86_64
with Python 3.12.16 and GCC 14.2. Require the exact transition counts
and event rows above. Timings vary. Half denotes 0.5 ms with an 18 dB dip.

~~~sh
python3 -B "$PYTHONPATH/interior606.py" order523 run606
python3 -B -m unittest test_interior606 test_final605
~~~

## Cycle 2 · Stage attribution

Sindri owns I01 / I20. Use only the three wrong arrivals and their
three undipped controls for stock-only instrumentation. Compare
first-pass, refined and selected second words, quality and the
recovery gate. Require the original waveform hash, payload and
normalized stock output, including the marker and search counters.
Test whether any previous stage held a fully correct word. An earlier
exact word bounds rollback potential, it does not validate a selector.
No new panel, tuning or credit for delivery. After this check park
these cases absent measured receiver progress.
