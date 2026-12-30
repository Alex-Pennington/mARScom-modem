# 603ba · Competing scores flag an exact word and miss the wrong one

December 29 · Sindri · P0 I20 · Preliminary [strict comparison](reach603az-results.md#next-check-603ba).
**Reject as a warning rule.** The [observer](visited603ba.py)
deduplicates all ranked words and all one- and two-bit neighbors of
the top eight. It reproduces the original best fit including ties.
Among candidates strictly improving fit over the retained word,
count strict prediction improvements too. The final column gives
the highest prediction difference in the better-fit subset.

| Seed · block | Distinct | Better fit | Both | Max prediction difference |
|---|---:|---:|---:|---:|
| 4807938 · 3 wrong | 8088 | 24 | 0 | −0.000227962 |
| 4809573 · 3 exact | 8088 | 12 | 0 | −0.015469021 |
| 4901320 · 1 exact | 8084 | 971 | 6 | +0.003208926 |
| 4903740 · 0 exact | 8090 | 1 | 0 | −0.023148930 |

Only an exact control triggers. No reference word enters the
observer. All normalized outputs match the archive. No substitution,
threshold tuning or gain. Keep the endpoint lock.

After [scratch setup through order523](lineage603-results.md#reproduction)
use a new directory. Require integer equality and absolute tolerance
0.000001 on differences.

~~~sh
python3 -B "$PYTHONPATH/visited603ba.py" "$PWD/wid0-exports" visited603ba
~~~

## Next check 603bb

Separately challenge the scope of 603ay. Count identical stock and
prediction wrong deliveries with aligned EOM and damage confined
to a partial word in the primary archive. Exclude the 5k+1 slice
already covered. On the first available wrong and matched exact pair
per origin and damage class check both complete-word disagreement
and extending it through a partial word. Match settings and length.
Require every wrong flagged and no exact flags. Include the single
path prediction-only exact control 4810983 separately. Keep receiver
decisions fixed. No generalization from selected records.
