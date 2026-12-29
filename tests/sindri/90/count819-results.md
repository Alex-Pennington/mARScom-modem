# 819 · No single weak-decision count rule separates the retained records

December 29 · Sindri · P0 I22 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/b17274ebd788c4519045eb4da3b58b673adfa037/SINDRI_STATUS.md)

**Reject this family as a stand-alone veto.** Among nine passing wrong
records, at most seven can be flagged without flagging any of 35 passing
exacts. The exact rejection on 8120101 early remains a separate open
case. These are selected traces, including correlated arms. The counts
describe these records only.

| Cumulative set | Wrong / exact | Separating ranks | Integer rules | Best coverage at zero exact flags |
|---|---:|---:|---:|---:|
| 803 and 810 | 4 / 12 | 65 | 973 | 4 |
| Add 802 | 6 / 15 | 17 | 40 | 6 |
| Add 812 and 813 | 9 / 35 | 0 | 0 | 7 |

Flag a record when at least k of its 96 commitment gaps are at most g.
At fixed k, a threshold exists exactly when the largest kth smallest
gap among wrong records is below the smallest kth gap among exacts.
The [checker](count819.py) verifies that bound by separately counting
gaps at each distinct transition. It found no pair where a wrong
record had every sorted gap at least as large as an exact record.
This leaves combinations of thresholds unresolved.

The lowest separating rank and smallest cutoff on 803 and 810 were
4 and 19. On the five disjoint 802 probes that caught both wrongs but
flagged exact 6830102 (fourth gap 14). The next descriptive choice
after adding 802, rank 51 and cutoff 204, missed late noisy 8120104
(326) and centered noisy 8120101 (206). The last four payloads were
already studied for other hypotheses. No new independent trial or
receiver change.

Retain the [803](fresh803-results.md), [810](taps810-results.md),
[802](survivor802-results.md), [812](shift812-results.md) and
[813](center813-results.md) captures. Run from the research checkout

```sh
python3 -B "$p/count819.py" "$d/803" "$d/810" "$d/802" "$d/812" "$d/813"
```

Expect the table exactly. Next bound any union of these threshold
rules under the same zero-exact-flag restriction before fitting one.
