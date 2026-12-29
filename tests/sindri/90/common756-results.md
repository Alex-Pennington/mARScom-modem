# 756 · Full waveform ranking helps only nonclean cases here

December 28 · Sindri · P0 I23 · Preliminary Linux x86_64 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/77d412c2c4652431af322b3e677ff2404c4c70df/SINDRI_BACKLOG.md)

**Retain the ranking diagnostic. Reject delivery from these results.**
Use the [754 lists](fraction754-results.md). Exclude each calibration
sample if any permitted lag would put a differing template sample
there. Fit one positive level and lag across all alternatives using
the remaining 1408–1918 flank samples. All 24 fits selected lag zero.

| Score | Exact / 24 | Paired gains / losses vs 753 on these inputs | Ties | Clean exact | Wrong with clean match |
|---|---:|---:|---:|---:|---:|
| Separate fits, inner | 14 | — | 1 | 12 | 0 |
| Shared fit, inner | 14 | 0 / 0 | 7 | 12 | 0 |
| Shared fit, full | 17 | 3 / 0 | 0 | 12 | 0 |

The three additional exact winners were all nonclean 7540102 cases
identified in [755](window755-results.md). Two replaced wrong choices
and one resolved a tie. Reversing list order changed no decision.
The full score adds residuals outside ±1201 samples at unit envelope,
excluding the outermost 24 samples of the recording on both ends.
No decision may borrow a clean flag. All seven lists without truth
still produced wrong nonclean winners. Check those lists against
same-seed, same-delay intact decodes before generating more alternatives.

## Reproduction

Use [755 prerequisites](window755-results.md#reproduction).

```sh
export OPENBLAS_NUM_THREADS=1
python3 -B tests/sindri/90/common756.py "$d/cache754" "$d/fraction754"
```

The [driver](common756.py) verifies list reversal and reports inputs,
truth present, exact, gains, losses, ties, exact all-clean, wrong
with a clean match and decisions with truth absent. Require the table
above and final row `full 24 17 17 3 0 0 12 0 7`. No general rate
inference from these correlated cases.
