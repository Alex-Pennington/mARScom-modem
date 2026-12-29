# 789 · Both copies can oppose the correct codeword on an exact decode

December 29 · Sindri · P0 I22 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/4db861c475ee2035a1fe7f4b93ab1249880be9ff/SINDRI_BACKLOG.md)

**Reject the presence of double hits as a damage test.** In both
[788](edge788-results.md) steps, the shortest optimum contained both
copies of 18 known coded bits. Every combined sign opposed truth.
Both messages still decoded exactly. The equivalent counts were
9 of 9 on both ramps. The frozen selector saw ties with complementary
intervals on all four. For example [1360,1440) and [720,1360)
cut the same repeat links but contain 18 and 257 fully covered
known pairs respectively. Only use the frozen shortest tie break.

Across the 12 damaged turns in [786](late786-results.md) and
[787](width787-results.md), 421 of 444 doubly covered coded bits
opposed truth, none zero. Of 660 singly covered bits, 154 opposed
truth and 50 were zero. These counts include payload and EOM,
exclude padding and count coded bits, not independent trials.

## Isolating the two effects

Keep the selected window fixed and substitute the corrected combined
values for one group at a time. Count errors over 1920 payload bits
and check the marker separately at the 2126-decision horizon.

| Group changed on 12 damaged turns | Errors | Newly wrong bits | Marker at 1920 |
|---|---:|---:|---:|
| Neither | 516 | 0 | 2 |
| Both copies inside only | 0 | 0 | 12 |
| One copy inside only | 309 | 158 | 8 |
| Frozen full interval | 0 | 0 | 12 |

All 16 full/dip controls and four 788 turns stayed exact with both
isolated substitutions. One-copy changes can restore a marker over
wrong data. The double-copy ablation only ties the full replay here.
It used the final observation for diagnosis and has no delivery or
runtime score. No new candidate. Ten damaged inputs are native
overlength rejects. Keep them excluded from #95.

## Reproduction

Use [783 setup](length783-results.md#reproduce) and run

```sh
python3 -B tests/sindri/90/copies789.py . ../cluster783
```

[Driver](copies789.py) reconstructs the 32 observations of 786–788.
This review reused their temporary traces. It checks the combined
soft input and stream prefix against stock. After seed and input,
columns give stock payload and marker errors, cost, then all optima
ordered by width and start. For each, read bounds, full-window
double count including padding, then (total, zero, opposed) for
zero, one and two copies inside among 664 known coded positions.
The last two triples are payload errors, new errors and marker for
double then single substitutions at the shortest optimum. Require
the counts above. Next check whether the same ablation explains
late errors at sigma 9000 on disjoint payloads, including any
disagreement with the full replay. Keep stock acceptance fixed.
