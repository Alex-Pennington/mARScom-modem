# 728 · Blind common gain trades recovered messages for other failures

December 28 · Sindri · P0 I23 · Preliminary x86_64 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/bc382202b73308b3cfada59ee24dc5a5b3f331e5/SINDRI_BACKLOG.md)

**Reject both common fits.** The two-thirds fit removed 15 residual
bits across 175 nonzero-floor inputs, but it broke three previously
restored messages and fixed three others. No net message gain. Equal
weights broke seven and fixed two. All 87 native exacts survived and
no short tail changed. These are retrospective first-block decisions
on [725](lower725-results.md) and [727](geometry727-results.md) traces,
with no receiver integration or EOM recomputation.

| Gain fit | Earlier 119 wrong blocks / bits | 724 (28) | 727 (28) | Restored of 88 | New wrong symbols vs 725 | Zero floor (9), separate |
|---|---:|---:|---:|---:|---:|---:|
| 725 independent | 0 / 0 | 3 / 6 | 11 / 56 | 74 | 0 | 9 / 431 |
| Common, two-thirds fixed | 3 / 3 | 2 / 6 | 9 / 38 | 74 | 4 | 9 / 417 |
| Common, equal | 4 / 4 | 3 / 10 | 12 / 68 | 69 | 20 | 9 / 415 |

[Fit](common728.py) one gain using the squared residuals of both raw
branches against a single constellation symbol. For equal weights use
the sum with both per-stream penalties, normalized by two. Subtract
the gain-independent variance and check the cost and path against a
direct fit of the weighted mean. For both fits slice the two-thirds
fixed-tap blend with that gain, retaining agreement at .90 and above.
All grid and penalty settings follow 725.

## Why the exact path lost

After blind selection, restrict the same objective to paths that
produce every correct output symbol. Trace back the cheapest such path
and compare it to the blind optimum. For all 14 nonzero-floor failures
of the two-thirds fit the constrained path reduced the data cost,
even adding the .001 penalty for distance from unity. The penalty on
adjacent gain changes reversed the preference in all 14. The mean
changes were −.00440043 in data, +.00040390 for unity and +.00594286
for adjacent changes. For equal weights only 18 of 19 exact paths
reduced the data cost. The earlier 119 include two-thirds failures
7190102/.74, 7200102/.90 and 7230104/.60. Each lost one bit.

Removing the change penalty may favor a third path that still fails.
Next test that possibility under the same .02 step limit, keeping the
unity penalty and checking all previous exacts. No proof of safety,
delivery improvement or generalization follows from the constrained fit.

## Reproduction

Use the [725 inputs](lower725-results.md#reproduction) and the saved
[727 capture](geometry727-results.md#reproduction). Same Linux x86_64,
Python 3.12.16 and NumPy 2.3.5 environment. No new modem runs needed.

```sh
export OPENBLAS_NUM_THREADS=1
p=tests/sindri/90
python3 -B "$p/common728.py" . "$d/shadow719" "$d/hold720" "$d/blend722" "$d/hold723" "$d/hold724" "$d/shift727"
```

Require exact counts and mean cost changes within 0.000001. Rows follow
table order. Columns give inputs, residual wrong blocks and bits,
restorations, exact losses, new wrong symbols, short tail changes,
losses versus 725 and new wrong symbols versus 725. Exclude the nine
zero-floor inputs from the other totals.
