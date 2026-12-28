# 712 · C12800US adjacent residuals and local gain

December 28 · Sindri · P0 I23 · Preliminary Linux x86_64 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/162a4268d57127094bc2f3df50b40d6fd634c4b0/SINDRI_BACKLOG.md)

**Reject the residual veto.** A 16-symbol test flagged five of five
wrong held-out payloads and zero of nine exacts. However, it would
discard an exact calibration payload. Neither a two-symbol test nor a
radial test met both requirements. The offline gain comparison below
still left five wrong messages. No receiver or delivery change.

## Matched observations

[Scratch observer](residual712.py) checks stdout and bytes against stock
on both paths. All 28 synthetic inputs returned matching file and stream
results with clean status, correct mode, EOM and full requested length.
Count the paths once. Against the intact controls, nine dips lost exact
delivery, zero gains or extensions. All 123 errors were in the first
block. No erasures or probe sign errors. Twelve intact, quarter-amplitude
and half-length controls were exact. Within each seed, the same signal
and noise feed all four full-length dips before envelope scaling.
Reported SNR can change. The short control has a new waveform.

| Seed | Channel | Bit errors at .90 / .85 / .80 / .70 |
|---|---|---|
|7120101|Clean|0 / 0 / 0 / 17|
|7120102|Noise|0 / 1 / 3 / 31|
|7120103|Clean|0 / 0 / 2 / 27|
|7120104|Noise|0 / 2 / 10 / 30|

[Checker](check712.py) uses the first 256 equalized symbols. Divide
squared distance to the nearest 64-QAM point by a quarter of the squared
spacing to its closest neighbor. Take the largest mean across adjacent
windows. Also average inward radial displacement divided by the decided
radius. Flag values at or above the smallest wrong score on seeds 1–2.
Hold those cutoffs fixed on seeds 3–4.

| Score | Cutoff rounded | Calibration losses / 10 | Test losses / 9 | Test misses / 5 |
|---|---:|---:|---:|---:|
| Pair | 0.61764153 | 3 | 4 | 0 |
| 16 symbols | 0.36988068 | 1 | 0 | 0 |
| Inward 16 | 0.07618134 | 2 | 0 | 1 |

The worst pair contained an erroneous symbol in only 6/9 wrong
payloads. At 7120102 the single-error .85 dip scored 0.617642 versus
0.629627 intact at 25.39 versus 25.52 dB. The longer window scored
0.369881 there, below the exact .80 dip at 7120101 (0.562906).
No common upper cutoff for this longer statistic preserves all exacts.

## Offline alternative

[Refit](refit712.py) estimates a local gain by least squares from
the eight symbols on either side of each decision, omitting the
center and truncating at block ends. Divide each observation by that
real gain or by the complex fit, then take the nearest constellation
point. Only afterward compare against intact first-block decisions.
The same XOR scrambler cancels in bit differences, checked against
native error counts and symbol locations. No observed tail change in
the short messages. No end decision recomputed.

| Fit | Bit errors | Fully corrected / 9 | Exact losses / 19 | New wrong symbols |
|---|---:|---:|---:|---:|
| Native | 123 | 0 | 0 | 0 |
| Real | 63 | 4 | 0 | 0 |
| Complex | 65 | 4 | 0 | 0 |

Both fits corrected .85 and .80 for both noisy seeds. The clean .80
two-bit case still had one error with either fit. All four .70 cases
remained wrong. These four dependent groups do not establish a
candidate, channel rate or transfer to the probe-assisted recoveries.
Challenge the real fit unchanged at .90/.85/.75/.65 on new draws.
Any remaining wrong, new error, changed tail or valid loss fails.

## Reproduction

Use [656 setup](shift656-results.md#reproduce) through setting d and job.
Python 3.12.16, NumPy 2.3.5 and GCC 14.2. The observer builds against
8441166 in scratch. Keep numeric traces outside Git.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1
p=tests/sindri/90
python3 -B "$p/residual712.py" . "$job" > "$d/res712"
python3 -B "$p/check712.py" "$d/res712"
python3 -B "$p/refit712.py" . "$d/res712"
```

Compare integer counts exactly and scores within 0.00001. Refit totals
list errors before and after, full corrections, losses, newly wrong
symbols and changed short tail symbols.
