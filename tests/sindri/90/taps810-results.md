# 810 · Initial feedforward coefficients can change a wrong 150S release

December 29 · Sindri · P0 I22 · [Frozen scope](https://github.com/Alex-Pennington/mARScom-modem/blob/ef8c118cd752968dda95e630958c9df8d2e28f69/SINDRI_STATUS.md)

**Keep the starting coefficients as a possible explanation.** Stock accepted
all eight synthetic messages with sequence EOM. On noisy 8100102, it
released five wrong bytes in record 7 before finish. The file path also
accepted a corrupt payload. Doubling the feedforward taps once at frame
252 cleared all 18 wrong bits in the rolling replay. Seven exact records
stayed exact, with no new errors or marker changes in the 776 observed bits.
One discordant noisy pair gives two-sided sign p = 1. This intervention
uses a known location. It does not establish an end-to-end delivery gain.

| Noisy seed | Wrong bits stock → replay | Minimum rival cost stock → replay |
|---|---:|---:|
| 8100101 | 0 → 0 | 254 → 744 |
| 8100102 | 18 → 0 | −149 → 547 |
| 8100103 | 0 → 0 | 89 → 579 |
| 8100104 | 0 → 0 | 5 → 369 |

The four paired clean controls had no errors and cost 1270 throughout.
Each independent 240-byte payload used [803](fresh803-results.md) noise
and its level-matched clean twin. These seeds are disjoint from 803,
807 and [the pending Pi comparison](arm808-results.md).

## Why the control matters

The [observer](taps810.py) stops an equalizer copy after 252 frames,
including five symbols already in lookahead. Multiplying all eleven
feedforward history samples and future inputs by two, dividing the taps
by two and quartering their LMS step preserves both the filter output
and the effective update. Feedback is untouched. On 8/8 inputs this
matched stock exactly for every equalized symbol through the available
snapshot and for the demapper and decoder inputs in block 7.

Leaving the taps unhalved instead gave exactly the same symbols and
decoder inputs as doubling the taps once in ordinary units with the
original step. That isolates an initial state effect. It leaves open
whether faster tracking also explains [807](stream807-results.md).
Only coded block 7 is substituted. Later adaptation, final EOM, release
gates and message delivery under intervention have not been tested.

## Reproduction

Use [683 setup](reliability683-results.md#reproduction) with modem
8441166 and cluster 97a4513 on Linux x86_64, Python 3.12 and GCC 14.
From the research checkout with the same job and private output paths

```sh
python3 -B "$p/taps810.py" . "$job" > "$d/810"
python3 -B "$p/check810.py" "$d/810"
```

[Checker](check810.py) requires the eight paired cases, stock release
identity, exact equivalence in both comparisons, all native path metrics,
rolling decisions and two independent rival searches. Match the table
exactly. Negative checks rejected a changed metric in either equivalence
pair, false release flag, changed seed and missing input. Next move the
tap intervention earlier and later to test dependence on timing.
