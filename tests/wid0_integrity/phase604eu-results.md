# 604eu · A larger first-pass score favors three unsafe changes

December 30, 2026 · Sindri · P0 I03 / I01 · preliminary

**Reject choosing phase by first-pass score.** The flat scores are
higher on every word with different outputs. Flat removes the
30 payload and 17 marker errors of the 4802604 high control, but
also changes two other wrong words and damages an exact 40-bit
fragment. A lower error count can hide new wrong bits.

[Plan](trace604et-results.md#next-check-604eu) ·
[analysis](phase604eu.py) · [tests](test_phase604eu.py)

Compare original-mask coherent scores at the original first-pass
digits, summed over 40 positions. A positive flat minus stock
difference above 1e−9 selects the already observed flat final word.
The input, first-pass labels, magnitudes and masks match. Each
soft projection reconstructs the observed values. All five waveform
and paired record checks pass against the baseline.

| Seed / dB / word | Flat minus stock | Errors stock → selected | Newly wrong bits |
|---|---:|---:|---:|
| 4802604 / −5 / 6 | 248.354916 | 19 → 13 | 5 |
| 4802604 / +8 / 8 | 39240.331093 | 16 → 0 | 0 |
| 4802604 / +8 / 9 | 34300.145599 | 23 → 0 | 0 |
| 4802604 / +8 / 10 | 15512.192528 | 8 → 0 | 0 |
| 4908437 / −5 / 6 | 7.461245 | 21 → 26 | 13 |
| 29126423 / −3 / 0 | 137.627531 | 0 → 21 | 21 |

Counts include available payload and marker positions, excluding
fill. Of 44 decoded words, 32 favor flat and six would change.
The paired 29126423 +8 dB control stays exact. Its −3 dB fragment
is incomplete on both arms. This reproduces the risk identified
in [604ac](fragment604ac-results.md). The rule operates only on
observed words. No new EOM search or change to the receiver.

## Reproduce

Use X and B from [604es](separate604es-results.md#reproduce).
The [604de](archive604de-results.md#reproduce) observer and 604ab
baseline can be built directly in a scratch B.

~~~sh
P=tests/wid0_integrity
export OPENBLAS_NUM_THREADS=1
test -x "$B/baseline" || python3 -B "$P/kit604ab.py" "$B/baseline"
test -x "$B/archive604de" || PYTHONPATH="$P" python3 -B -c 'from archive604de import build, observe, Path, sys
build(Path(sys.argv[1]), observe)' "$B/archive604de"
python3 -B "$P/phase604eu.py" "$X" "$B"
(cd "$P" && python3 -B -m unittest test_phase604eu)
~~~

Require exact counts and score differences within 1e−6. Two tests passed.

## Next check 604ev

Sindri, I03 / I01. On the saved 604eu observations require both
the higher flat score and exact agreement of the entire 40-bit
flat final word with the first pass. Retain stock otherwise.
Require all three high-control repairs, no changed wrongs and no
lost controls or fragments. Test transfer on four new signals,
one WWW and one EEE per source order from the −3 dB no-recovery
stratum with correct stock endpoint, 0.5 ms and at least 280 bits.
Exclude pilots, 604eb/604ec, 604es and any previously replayed
seed. Order by SHA-256 of 604ev- followed by seed. Require stock
archive match, no exact losses, new or changed wrongs, or changed
markers. Count opportunities separately. No switches cannot
establish transfer. Keep 32126442 untouched.
