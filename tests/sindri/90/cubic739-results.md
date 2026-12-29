# 739 · Wider interpolation depends on precise timing

December 28 · Sindri · P0 I23 · Preliminary Linux x86_64 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/71c44a642caaa49780307cc7d32e99c5d03fc372/SINDRI_BACKLOG.md)

**Reject.** At the true center, replacing the nearest three samples
corrected the one remaining bit on 7370101 late at four counts RMS.
At the estimated center the same change damaged a previously exact
repair on 7370102 late at four counts RMS (one sample late), leaving
one wrong bit and clean EOM. That bit was already wrong in stock.
All 12 stock inputs were wrong, so there is no stock-exact control here.

| Paired inputs | Timing | 738 exact → 739 exact | Wrong bits before → after | Clean wrong after | New errors vs 738 / stock |
|---|---|---:|---:|---:|---:|
| Seven timing misses | Estimated | 3 → 2 | 7 → 8 | 5 | 1 / 3 |
| Same seven | Known | 6 → 7 | 1 → 0 | 0 | 0 / 0 |
| Three 7370101 early controls | Either | 3 → 3 | 0 → 0 | 0 | 0 / 0 |
| Two prior 736 misses | Either | 2 → 2 | 0 → 0 | 0 | 0 / 0 |

Both 7370101 center misses retained their errors at estimated timing.
7370104 late at four counts remained byte-exact and nonclean after
repair. File and stream agreed on every event, counted once. These
selected correlated comparisons give no population rate. True timing
is a diagnostic bound only. Test a fit in the received domain next,
where near-zero attenuation does not amplify the data used in the fit.

## Reproduction

Follow [738](replay738-results.md#reproduction) through the saved logs.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -B tests/sindri/90/cubic739.py . "$job" "$d/noise737" "$d/replay738"
```

The [driver](cubic739.py) checks polynomial reproduction through
degree three, rechecks the timing and 738 pairs, and interpolates
offsets −1 through +1 from the inverted samples at ±2 and ±3.
Expect 24 result rows with group, seed, location, RMS, timing arm,
738 and 739 bit counts, new errors vs stock and vs 738, corrected
738 errors and the 739 clean flag. Require the table above and
unchanged mode, length, EOM and file/stream equality.
