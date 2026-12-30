# 604bq · The fresh lists duplicate one another and agree on four wrong words

December 30 · Sindri · P0 I01 / I04 · Preliminary [four-seed diagnostic](ascent604bp-results.md#next-check-604bq).
**Reject phase-list agreement on fresh inputs.** The native
receiver delivered all four aligned messages exactly. In shadow,
the first and refined labels were identical on all 22 complete
aligned words. The two ordered lists of 1,536 proposals were also
identical in every case. Four unanimous decisions were wrong,
all on one seed. No receiver output was changed.

| Seed | Expected payload bits | −3 dB native | +8 dB native | Aligned full words low / high |
|---|---:|---|---|---|
| 30126411 | 120 | Acquired, failed identification, zero blocks | Exact | — / 3 |
| 30126412 | 304 | Exact | Exact | 7 / 7 |
| 30126413 | 216 | Acquired, failed identification, zero blocks | Identified, three blocks, no EOM | — / — |
| 30126414 | 216 | Identified, one block, no EOM | Exact | — / 5 |

Only 30126412 supplies aligned words at both levels. Keep the
other four of eight signals missing for scoring. Do not infer
a population error rate or count blocks as independent signals.
Only full 40-bit words in confirmed payloads were scored.

## Search and controls

The [fresh observer](fresh604bq.py) verifies uninstrumented versus
instrumented wave hashes and normalized receiver output on every
signal. Search alone never created an agreement, so the specific
test of newly created agreement has zero opportunities. All 18
initially exact pairs stay exact. Three already wrong pairs move
one step, one does not move. Both parity allocations retain the
18 exact agreements and abstain on the four wrong agreements.
These are shadow comparisons. No delivery gain or ARM candidate.

| 30126412 | Nearest center word errors | Center leader errors before → after | Full score margin before → after | Native-list leader errors under same fitted score |
|---|---:|---|---|---:|
| −3 dB / 4 | 8 | 29 → 31 | −0.193213 → −0.184707 | 0 |
| −3 dB / 6 | 5 | 11 → 10 | −0.132713 → −0.104359 | 0 |
| +8 dB / 4 | 7 | 15 → 16 | −0.023616 → +0.006287 | 12 |
| +8 dB / 6 | 4 | 6 → 6 | −0.202862 → −0.202862 | 0 |

The [origin check](origin604bq.py) verifies that native refinement
is exact in all 22 words. Margins subtract truth and divide by
mean truth energy over fingers. The [mask comparison](mask604bq.py)
holds correlations, training labels, width and ranking score fixed.
The center list uses finger 7. Native also uses 11 and 12 and,
except on low block 4, 13. Native candidates restore coverage
on all four. On high block 4 a 12-error rival still beats truth
by 0.028612 using the experimental fit, even after combining the
two lists. Stock ranks truth first. Track this as a ranking failure
separate from the four center omissions.

## Reproduction

Use the [604ax capture](source604ax-results.md) for the frozen fit.
Linux x86_64, GCC 14.2, Python 3.12, NumPy 2.3.5 and SciPy 1.17.0.
Seeds and paired settings were [frozen before testing](https://github.com/Alex-Pennington/mARScom-modem/blob/c97292eaf463241b1681e93766b70e50558b3899/tests/wid0_integrity/ascent604bp-results.md#next-check-604bq).
Build both probes in a fresh directory outside Git. Require exact
tables and normalized margins within 0.00001. Preserve scratch for
the next comparison. Tags in the report give full agreement before
and after search followed by the two disjoint orientations. E is
exact, W wrong and a dash means abstention.

~~~sh
export OPENBLAS_NUM_THREADS=1
D=$(mktemp -d)
P=tests/wid0_integrity
python3 -B "$P/fresh604bq.py" build "$D"
python3 -B "$P/fresh604bq.py" capture "$D"
python3 -B "$P/fresh604bq.py" report "$D" "$SOURCE604AX"
python3 -B "$P/origin604bq.py" "$D" "$SOURCE604AX"
python3 -B "$P/mask604bq.py" "$D" "$SOURCE604AX"
(cd "$P" && python3 -B -m unittest test_ascent604bp)
~~~

## Next check 604br

Sindri, I01 / R03. Compare the high block 4 wrong leader with
truth at each level on the same payload. Separate the frozen
energy and phase terms by finger. Compare the native soft rank
and the fitted rank. Check whether the exact same rival exists
at low SNR and whether its margin switches sign. Use block 6
as the paired control. No refitting or substitution.

R05, Sindri. Next separate the two zero-block identification
failures by checksum, interleaver and WID using instrumented
parity. R04, Sindri. For the two identified no-EOM cases, locate
the first missing word and verify timing before attributing it
to a channel path. Require unchanged hashes and normalized output.
