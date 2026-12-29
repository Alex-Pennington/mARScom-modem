# 818 · Small decision gaps miss half the corrupt 150S releases

December 29 · Sindri · P0 I22 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/f0ff486c2436e4f233dea09f8a2dcd3ac8ee2770/SINDRI_STATUS.md)

**Reject the minimum-gap flag.** A cutoff of two raw cost units,
motivated by [817](cost817-results.md), flagged 2/4 wrong records
and 0/12 exact records on separate retained payloads. Raising it to
19 to catch all four would also flag exact 8100104 at five. No
minimum-gap cutoff separates even these observed inputs.

| Noisy seed | Stock errors | Minimum gap | First minimum bit |
|---|---:|---:|---:|
| 8030101 | 14 | 1 | 657 |
| 8030102 | 0 | 73 | 668 |
| 8030103 | 22 | 0 | 652 |
| 8030104 | 6 | 19 | 641 |
| 8100101 | 0 | 254 | 709 |
| 8100102 | 18 | 9 | 704 |
| 8100103 | 0 | 79 | 674 |
| 8100104 | 0 | 5 | 659 |

All eight matched clean records were exact with minimum 1270. The
[diagnostic](flag818.py) uses only soft inputs and the emitted bits
to score each decision. For each position 624–719 it subtracts the
best cost consistent with the decision from the best cost forcing the
opposite through 34 further inputs. It checks all native path metrics
and recomputes the minimum at its own horizon by an independent forward
search. The gap measures commitment at an individual instant, unlike
the [closed excursion cost](rival684-results.md). Truth is used only
for evaluation. No receiver change.

Retain [803](fresh803-results.md) and [810](taps810-results.md)
captures outside Git. Run from the research checkout

```sh
python3 -B "$p/flag818.py" "$d/803" "$d/810"
```

Expect the table and a failed screen. Test whether a count of weak
decisions can distinguish the two missed wrongs without flagging
an exact record. Check all thresholds as a descriptive bound only.
