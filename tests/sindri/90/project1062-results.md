# 1062 · Two paired projections restore missing Playback transitions

December 29 · Sindri · P0 I22 Playback · Preliminary [coverage check](abstain1061-results.md#next-check-1062).

On 10030101 the [paired projections](project1062.py) use two
half-feedback repeat columns at once on the saved native trajectory.
Add each rolling word separately to stock paths across the three
timings. The [lower bound](join1058.py) uses truth only for scoring.

| Columns | Donor errors | Minimum errors | Missing transitions | Legal words |
|---|---:|---:|---:|---:|
| Stock | — | 7 | 13 | 190 |
| 01 | 15 | 7 | 13 | 270 |
| 02 | 1 | 1 | 4 | 259 |
| 03 | 0 | 0 | 0 | 259 |
| 12 | 8 | 7 | 4 | 606 |
| 13 | 4 | 3 | 5 | 310 |
| 23 | 0 | 0 | 0 | 259 |
| All pairs | — | 0 | 0 | 1323 |

Pairs 03 and 23 each supply the exact word directly. No triples needed.
All six preserve zero minimum errors on 10500102, 10030102 and
10500101. Their donor errors in table order are 8/3/7/3/7/7 on
10500102 and all zero on both other controls. Reachability alone
gives no selection guarantee. No acceptance or receiver changes.

Use [1059 setup](repeat1059-results.md) and require the table.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/project1062.py "$D" "$FRESH" "$MORE" "$D/cache1050" "$D/trace1023"
~~~

## Next check 1063

Append the six direct donors to the bounded expanded stock list
without recombining the additions. Deduplicate before scoring.
On all four signals require a strict two-interval exact winner at
every timing. Remove the exact word and require abstention on all
four lists at every timing. Reject integrity on any wrong preference.
No new receiver runs.
