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

### Decision after stage attribution

**Park all three failures at cycle 2.** No first-pass or refined word
was exact on any of them. A choice among the three observed stages
could restore 0/3 deliveries even with truth. This is an upper bound
for these choices alone. All six [stock traces](stages606.py) reproduced
the original waveform hashes, reference payloads, returned bytes, WID,
markers, block counts, search counters and exposure fields. Timing and
memory fields were excluded from parity. The six traces add no trials.

| Seed | Dip quality | Delay returned, samples | Errors, first → refined → selected | Undipped quality | Undipped errors |
|---|---:|---:|---:|---:|---:|
| 26123201 | 0.303297 | 0 | 12 → 17 → 17 | 0.888550 | 0 → 0 → 0 |
| 26123202 | 0.264767 | 0 | 18 → 19 → 19 | 0.854630 | 0 → 0 → 0 |
| 26123213 | 0.277253 | 19 | 30 → 6 → 26 | 0.852087 | 0 → 0 → 0 |

All three faded words passed the boundary test and fell in the
[0.25, 0.32) recovery window. The first two requested a delay but
received zero, so neither reached the two-path search. The nominal
0.5 ms spacing is 4.8 samples at 9600 Hz, below the
[receiver's eight-sample minimum](../../third_party/m110-modem/src/m110d/appd_rx.h).
This does not establish which peaks were present. The undipped
controls were above the search window. On 26123213 recovery added
20 errors net to an already wrong word. Undoing that replacement
would still deliver six errors. Preserve all gates. Reopen these
cases only to regression-test an independently useful new word
generator. No stage rollback or release change.

With the private 606 results from the commands above, require the
table exactly, allowing 0.000001 for displayed quality.

~~~sh
python3 -B "$PYTHONPATH/stages606.py" order523 run606/results trace606
python3 -B -m unittest test_stages606
~~~

## 607 · Fresh short-delay test

Sindri owns I01 / R04. The next question is whether two separately
decoded neighboring words can supply a reliable signed delay when
the preamble estimator returns zero. Do not repeat the
[relaxed threshold](delay-results.md) or [preamble-only search](fit524-results.md).
Freeze the implementation before scoring. In a buffered diagnostic,
fit one and two paths on the re-encoded preceding and following words
separately. Require matching first and refined bits on each neighbor,
the same unique signed lag of magnitude 4–7 samples on both and
lower held-out error than the single path on both. Abstain on ties.
Use neither truth nor the middle word for selecting delay. Permit
one extra stock word search only at an identified byte-aligned
stock endpoint, strictly inside the payload. Keep the original
marker and all incomplete outputs unchanged.

Use disjoint seeds 26123300–307 with paired 0.5 ms and single-path
channels, each with and without the second-word dip. Add four new
clean and four noise cases 26123308–315. Keep 606's waveform settings,
lengths, fade depth and paired arm order. Compare 40 shared-audio pairs.
Reject any single-path activation, new or changed wrong, exact loss,
fragment or marker change or noise delivery. Require at least one
fresh exact gain, exposed exact controls and a CPU comparison before
advancing. Report an unexposed pilot as inconclusive.
