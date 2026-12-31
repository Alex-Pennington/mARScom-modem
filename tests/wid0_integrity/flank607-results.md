# WID 0 · A single path fooled both neighboring words

December 31 · Sindri · P0 I01 / I04 / R04 · preliminary offline, cycle 1.
[Plan](https://github.com/Alex-Pennington/mARScom-modem/blob/8c91b9c0d826eb75526de0d0b1124ff7b1202974/tests/wid0_integrity/flank607-plan.md)
· [Pinned implementation](https://github.com/Alex-Pennington/mARScom-modem/blob/ae4296f40accaaa06d9bc0bf6467c6585875647e/tests/wid0_integrity/flank607.py)
· [Tests](test_flank607.py)

**Reject the fixed-timing rule.** It ran one extra search on 16 single-path
controls, changing one wrong payload into another. Both receivers
delivered 27/36 exact (75%), three wrong and six incomplete. No gains,
exact losses, wrongs prevented or newly wrong deliveries. All first
markers, lengths and incomplete bytes matched. Neither arm delivered
on any of the four filtered noise inputs.

| Paired input | Exact / wrong / incomplete in both | Eligible | Extra searches | Stock / trial thread CPU s |
|---|---:|---:|---:|---:|
| 0.5 ms, dip | 4 / 1 / 3 | 2 | 1 | 2.552 / 2.907 |
| 0.5 ms, no dip | 8 / 0 / 0 | 0 | 0 | 2.483 / 2.535 |
| Single, dip | 3 / 2 / 3 | 3 | 1 | 2.472 / 2.787 |
| Single, no dip | 8 / 0 / 0 | 0 | 0 | 2.514 / 2.466 |
| Clean | 4 / 0 / 0 | 0 | 0 | 1.208 / 1.195 |
| Noise | 0 / 0 / 4 | 0 | 0 | 1.330 / 1.374 |

At nominal +8 dB the 18 dB local dip stressed one interior word.
All wrongs were confined to payload bytes 6–10. A zero estimate
below means abstention. Left and right refer to decoded neighbors.

| Seed | Faded channel | Left / right samples | Word errors, stock → trial |
|---|---|---:|---:|
| 26123300 | Single | 0 / +7 | 0 → 0 |
| 26123301 | Dual | −4 / −4 | 0 → 0 |
| 26123301 | Single | 0 / −4 | 19 → 19 |
| 26123304 | Single | −4 / −4 | 20 → 18 |
| 26123307 | Dual | +5 / −4 | 21 → 21 |

The two matching decisions have identical signed lags but different
physical channels. On the single path, 22 bits flipped, correcting
12 errors and corrupting 10 correct bits. The −4 estimate is at the
search boundary. Agreement alone cannot establish an echo. The dual
control exposed an exact message and retained it.

One instrumented pass took 12.559 vs 13.265 thread seconds (+5.62%).
40 unique waveforms, all disjoint from the preceding 80. Four stress
conditions per seed share randomness. Only eight stress seeds and
zero paired exact discordances preclude a population or fixed-rate
sensitivity claim. The instrumented stock arm also stores the words.
No production change or ARM candidate.

## Reproduction

Linux x86_64, Python 3.12.16, GCC 14.2 with static C++17 support.
From the pinned implementation checkout, build in an empty private directory.

~~~sh
export ROOT="$PWD" PYTHONPATH="$PWD/tests/wid0_integrity"
D=$(mktemp -d)
cd "$D"
python3 -B -c 'import generate,predictive_panel,order523,os,pathlib; generate.build(pathlib.Path(os.environ["ROOT"])); predictive_panel.build(); order523.build()'
python3 -B "$PYTHONPATH/flank607.py" order523 fixed
python3 -B -m unittest test_flank607
~~~

Require the exact counts, signs, searches, payload changes and
single-path rejection. CPU times will vary.

## Cycle 2 · Fractional timing control

Sindri owns I01 / I04 / R04. A slightly mistimed direct pulse might
make the shortest available echo look useful. Compare each model at
offsets from −2 through +2 samples in half-sample steps. Minimize
normalized held-out error over timing separately for the direct-only
model and for each two-path lag. Keep both neighbors, the strict
0.02 improvement floor, all recovery gates, original search timing
and endpoint lock unchanged. Offset selection reuses the score. It
does not provide an independent performance estimate.

Check only the three dual or single examples with nonzero votes
on **both** sides. Require identical waveform hashes and stock outputs,
no single activation, no damage to either dual case and retention of
a nonzero matching lag on the exact dual control. Stop if these fail.
Otherwise use the [same frozen controls and gates](flank607-plan.md)
with fresh seeds 26123400–26123415, no tuning or expansion. Score the
40 new pairs separately. Require a fresh exact gain and exposure on
an exact message. Park the original cases after this check absent
measured progress.

### Decision at the timing check

**Reject and park both delay rules.** [Cycle 2](fractional607.py)
matched all three archived waveforms, truths and normalized stock
records. Choosing timing separately preserved the spurious search.
On 26123304 the single-path trial returned exactly the same changed
wrong payload as before. The held-out improvement on each side still
exceeded the 0.02 cutoff. Delay agreement is not explained solely by
the fixed nominal timing in this test.

| Input | Left and right winning lags | Best normalized improvements | Trial vs stock |
|---|---|---|---|
| 26123301 dual | −4, −4 | 0.144508, 0.432804 | Exact retained |
| 26123304 single | −4, −4 | 0.049374, 0.044784 | Wrong changed |
| 26123307 dual | +5, −7 | 0.324880, 0.534121 | Same wrong |

These are three selected diagnostics. No additional gains, loss of
exact deliveries or new wrong deliveries. Total instrumented CPU
1.081 vs 2.603 s. No fresh cycle 2 holdout was opened. Leave
26123400–26123415 unused. Reopen only for an independently supported
way to distinguish a real echo from a single-path fit. Keep the
native eight-sample exclusion.

From a checkout containing the [timing tests](test_fractional607.py),
after the reproduction above, expect True, False, True and a stop
before the holdout. Profile fields show best signed lag, direct and
dual time offsets in half samples, nominal gain for that lag and best
gain in millionths. Allow 0.000001 for normalized quantities.

~~~sh
python3 -B "$PYTHONPATH/fractional607.py" order523 fixed/results profiled
python3 -B -m unittest test_fractional607
~~~
