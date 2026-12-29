# 820 · Even a union of weak-decision counts misses late 8120104

December 29 · Sindri · P0 I22 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/9cdf6cd4fd03a1752ba378f288f6f97e1169f470/SINDRI_STATUS.md)

**Reject the union.** On the [819 set](count819-results.md), flagging
every wrong record reachable by any combination of these count rules
joined by OR, without flagging an accepted exact, reaches 8/9 at best.
The same late-noise message still escapes when its entire payload is
omitted. This bound does not apply to other features or conjunctions.

| Test of maximal union | Wrong flagged | Exact flagged |
|---|---:|---:|
| In sample, optimizing against accepted exacts | 8/9 | 0/35 |
| Omit one payload seed at a time, 17 groups | 8/9 | 4/35 |

For each rank k, use the smallest kth gap among accepted exacts minus
one as the largest integer cutoff allowed. Every individually safe
count flag is contained in the union over those 96 cutoffs. Late
8120104 fails to trigger at any rank. Four noisy exact records supply
the limiting gaps, with ties assigned by name. Seeds 8100104, 6830102,
6840102 and 8030102 account for 3, 44, 4 and 45 ranks respectively.
Those same four are false flags when held out. The early exact rejection
8120101 remains excluded. These are correlated selected records and
the omission test is a stability diagnostic. No independent efficacy
estimate or native gate change.

Use the [819 inputs](count819-results.md#reproduction). Run the
[union check](union820.py) from the research checkout

```sh
python3 -B "$p/union820.py" "$d/803" "$d/810" "$d/802" "$d/812" "$d/813"
```

Require the counts and limiting ranks above. Next test whether the
late seven-bit error forms a closed rival already cheaper than truth,
and decompose its cost across the observed coded positions.
