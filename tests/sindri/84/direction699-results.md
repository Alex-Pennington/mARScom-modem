# 699 · Opposite turns are not a reliable sign test

December 28 · Sindri · P0 I15 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/d64527706446c239ab8e4bfaab846fa250017f6f/SINDRI_BACKLOG.md)

**Reject directional contrast.** In 12 new streams, four exact messages
would be reversed and 685 of their first 686 replay bits corrupted. The receiver
itself was unchanged. This is an offline, clock-assisted 150L diagnostic
on x86_64. It does not address I16 missing-marker LAST.

## Test and negative controls

Split [698](timing698-results.md)'s 492 centered lag-12 complex products
into two sequences by join direction. For each sequence sum the products
after carrier removal and divide by the sum of their magnitudes. The
absolute difference of the two imaginary parts measures opposing turns.
For offset four only, predict reversal at a pooled real score of at least
0.3711275 and difference below 0.70. Both thresholds used 698 for
exploration. The difference cutoff sits between the 0.255 maximum
on filtered sustained turns and the 1.162 minimum on smooth splits.

[Screen](direction699.py) on retained 680–682 and 696–698 evidence
(144 arms, including dependent variations and training cases) flagged
36 of 50 wrong streams, leaving 14 wrong 100-byte deliveries. None of
94 exacts was flagged. The misses were the four noisy sustained 681,
four noisy sustained 682 and six sustained noisy 696 controls.

For disjoint seeds 6990101 and 6990102 use 698's filter and 32-sample
turns without dips. On splits change only the sense of rotation. Compare
alternating +π and −π with successive +π turns. Both end at the same
sign after each transition. No truth enters the score.

| Stream arm | Native exact | Predicted switches | Imaginary difference |
|---|---:|---:|---:|
| Intact | 2/2 | 0 | 0.0061–0.0389 |
| Sustained | 0/2 | 2 | 0.0061–0.0389 |
| Alternating splits | 4/4 | 0 | 1.2101–1.2949 |
| Same-sense splits | 4/4 | 4 | 0.0442–0.0746 |

Both sustained inputs accepted 100 wrong bytes. Each split delivered
all 300 bytes exactly. Changing sign gave zero prefix errors on the two
wrong cases but 685 on all eight exact splits. Six arms share a payload,
and the two split types in each direction are related controls.
A post hoc change to sum the absolute imaginary components instead of
subtracting them avoided those four reversals but missed 15 of 50 prior
wrong streams. Reject this alternative too. Neither test demonstrates
pre-release feasibility or estimates field prevalence. Investigate
noise sensitivity with gain, timing and sign held fixed before any
new threshold. No integration or cluster candidate.

## Reproduce

Keep the directories and software from [698](timing698-results.md#reproduction)
and [697](shape697-results.md#reproduce). Run once per unused scratch location.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1
set -- "$d/split" "$d/noisy" "$d/edge" "$d/notch" "$d/signed" "$d/angle" "$d/shape" "$d/timing" "$d/held"
python3 -B "$p/direction699.py" saved "$@" > "$d/s699"
python3 -B "$p/direction699.py" fresh "$d/r652/stock" "$d/state" "$d/turns" > "$d/f699"
python3 -B "$p/check699.py" "$d/s699" "$d/f699" "$d/turns" "$@"
```

[Independent FFT audit](check699.py) checks bytes, votes, block passes,
sequence end, scores and predictions. Expect 144 [50 0 14 0 15] and
12 [2 4 0 0 0]. Fields after sample size are native wrong, flagged exact,
missed wrong and the last two repeated for the exploratory alternative.
