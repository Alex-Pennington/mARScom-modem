# 713 · A positive gain cannot repair every C12800US error

December 28 · Sindri · P0 I23 · Preliminary Linux x86_64 · [Frozen scope](https://github.com/Alex-Pennington/mARScom-modem/blob/a064d4fe34ebb149520c48dcbdcb8126562d12a5/SINDRI_BACKLOG.md)

**Reject both frozen rules.** On [four fresh seeds](hold713.py)
the 16-symbol cutoff 0.36988068 caught nine wrong messages and
flagged two of 19 exacts. Both false flags occurred on 7130104,
at floors .90 and .85 (0.378370 and 0.493262). Real gain reduced
184 wrong bits to 113 and corrected two payloads, leaving seven wrong.
No new symbol errors on this first pass. These are offline first-block
comparisons. No receiver changes, release decisions or ARM claims.

## Paired results

Both file and stream matched on all 28 inputs including output hashes
and selected measurements. All reported clean, EOM and intended length.
All intact, quarter-level and short controls were exact. Against intact,
nine dips lost exact delivery, with zero gains or extensions. All errors
were in the first 256 symbols. Entries below give native and real-gain
bit errors. The .90 arms were all exact before and after.

| Seed | Channel | .85 | .75 | .65 |
|---|---|---:|---:|---:|
|7130101|Clean|0 / 0|7 / 0|31 / 20|
|7130102|Noise|1 / 0|15 / 7|39 / 30|
|7130103|Clean|0 / 0|11 / 2|37 / 30|
|7130104|Noise|0 / 0|11 / 3|32 / 21|

## A geometric limit

[Intersect the distance inequalities](ray713.py) for a real scale t > 0,
observed symbol y, correct point a and every other point b. For a to be
nearest, 2t Re(y conjugate(b−a)) must be at most |b|²−|a|².
Verify interior witnesses by reslicing. Use exact intact controls only
to identify the target during evaluation. Paired symbol differences
and XOR bit counts match all native errors.

On 712 all 105 wrong symbols had a feasible interval. On 713 only
150 of 151 did. For 7130103 at .65, zero-based index 126, the
equalizer produced −0.53732348 − 0.01570531i. Label 42 requires
−0.58842897 + 0.11768600i. Its conjugate 46 is closer for every
positive scale because the observation has negative imaginary part.
The full constraints require t ≥ 0.902467 and t ≤ 0. This rules out
positive gain alone at this observation, even with perfect gain selection.
It says nothing about other equalizers. No adjacent pair of individually
feasible symbols had disjoint intervals on these draws.

Repeating the real fit three times using the latest labels and original
observations reduced 713 errors to 56 bits, but left five wrong messages
and introduced errors at two previously exact symbols. Reject.

## Alternative with adjacent complex terms

[Local least squares](local713.py) uses eight observations either side,
omitting training rows that contain the target decision. Add two units
of weight on the identity channel. Fit a complex scalar, or include both
immediate neighbors and subtract their estimated contribution before
dividing by the center coefficient. Check the normal equations against
augmented least squares. Evaluate once with native decisions.

| Group | Model | Wrong bits | Fully corrected of 9 | Exact losses | New symbol errors |
|---|---|---:|---:|---:|---:|
|712|Scalar|72|2|0|0|
|712|Three taps|82|2|0|5|
|713|Scalar|126|1|0|2|
|713|Three taps|127|1|0|5|

No short tail symbol changed. Three taps recovered 126 at
−0.54529729 + 0.01665094i but broke index 105 on the same input.
Other 713 errors introduced were 7130103/.75 index 71 and
7130104/.75 indices 91, 109 and 110. Reject despite no fully exact
message lost. These fits are exploratory on the same retained inputs.

For diagnosis only, replace predictor labels with intact decisions on the
nine damaged inputs per group. The three-tap fit left three bits wrong
on 712 and 16 on 713. Three previously correct symbols became wrong in
713. Only 7130104/.75 index 110 overlapped the five new errors above.
Thus correct labels alone do not make the fit safe. Next isolate window
length and neighbor contributions there and at 105 and 126. Require no
missed wrong deliveries or introduced errors and no valid loss before
considering integration and protection of all 49 recoveries.

## Reproduction

Use [712 prerequisites and retained output](residual712-results.md#reproduction).
Do not repeat old captures. Use a fresh scratch path for the new data.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1
p=tests/sindri/90
python3 -B "$p/hold713.py" . "$job" > "$d/hold713"
python3 -B "$p/hold713.py" --check . "$d/hold713"
python3 -B "$p/ray713.py" . "$d/res712" "$d/hold713"
python3 -B "$p/local713.py" . "$d/res712" "$d/hold713"
```

Require exact counts and numeric values within 0.00001. The ray totals
count wrong and infeasible symbols, messages with each, conflicting
adjacent pairs and messages with conflicts. Fit rows list wrong bits,
full corrections, exact losses, newly wrong symbols and short tail
changes. The diagnostic intact-label rows give wrong bits, corrections,
new symbol errors and overlap with native-predictor errors.
