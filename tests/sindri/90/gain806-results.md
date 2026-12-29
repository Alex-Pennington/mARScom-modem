# 806 · The 150S error depends on level before equalization

December 29 · Sindri · P0 I22 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/eddbec57f65af750924a700eca7c477a26961b23/SINDRI_STATUS.md)

**Preliminary localization only.** Doubling the complex input to the
decision feedback equalizer (DFE) over the known stress interval made
truth uniquely first in all four noisy blocks. Rolling errors in those
blocks went from 42 to zero. Halving the input gave 156 errors, including
33 on the previously exact noisy case. Every matched clean control stayed
exact at all three levels. No prior byte, decided lookahead or marker
change in this isolated replay.

| Noisy seed | Half / stock / double block errors | Minimum rival cost at half / stock / double |
|---|---|---|
| 8030101 | 41 / 14 / 0 | −2268 / −46 / 544 |
| 8030102 | 33 / 0 / 0 | −1188 / 111 / 446 |
| 8030103 | 43 / 22 / 0 | −2182 / −118 / 458 |
| 8030104 | 39 / 6 / 0 | −1600 / −204 / 414 |

[Observer](gain806.py) replays the DFE from its original pretraining
and scales only frames 252–287 of the complex series entering it.
This changes adaptation as well as instantaneous level. The phase
offset, demapper options and all coded blocks except 7 remain stock.
Unity reproduces the entire equalized vector and soft decisions exactly.
All eight baseline captures matched [803](fresh803-results.md) including
PCM, state metrics and verdicts. [Scorer](check806.py) reconstructs the
35-step rolling output and closed costs as in [805](list805-results.md).

The experiment knows the impairment location. Freezing adjacent coded
blocks suppresses possible effects from lookahead and subsequent tap
history. The original delivery flags do not apply to this replay.
This is neither an implementable detector nor a validation of message
delivery. Test the complete path without a selected interval next.

After [803](fresh803-results.md), in the same environment run

```sh
python3 -B "$p/gain806.py" . "$job" > "$d/806"
python3 -B "$p/check806.py" "$d/806" "$d/803"
```

Expect exact integers. After gain the columns are minimum single rival
cost, optimistic truth rank, prior errors, record errors, lookahead
errors, newly wrong bits and marker change. Clean margins are 1270.
