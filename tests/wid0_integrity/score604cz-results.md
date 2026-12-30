# 604cz · Added proposals correct one word and change another wrong winner

December 30, 2026 · Sindri · P0 I01 / R03 · preliminary

**Reject direct selection.** Among five selected wrong blocks, both
arms would correct 29126412/3. Neither would correct 29126417/0.
On 29126415/4 native, the score favors a different wrong word even
more strongly than it favors the correction. Fewer wrong bits still
means wrong. These are shadow choices. Actual deliveries were unchanged.

[Plan](novel604cy-results.md#next-check-604cz) · [scorer](score604cz.py)
· [tests](test_score604cz.py). Check waveform and both records against
604ab. Match all ranked entries and emitted words to 604cn. Score 64
additions after selection and check overlapping scores exactly. Retain
all 1,537 entries and their eight original neighborhoods. Only original
visits and the 64 additions may win. No new expansion. Values below
are native / flat at −3 dB. Margin is best addition minus best original
score, maximizing normalized explained energy over the three offsets.

| Seed / block | Original errors | Shadow errors | Margin native / flat | Shortest route starts |
|---|---:|---:|---:|---:|
| 29126412 / 3 | 24 | 0 / 0 | +0.000839925 / +0.000839925 | 1 / 2 |
| 29126415 / 0 | 23 | 23 / 23 | −0.006692584 / −0.001874446 | 0 / 0 |
| 29126415 / 4 | 27 | 22 / 27 | +0.001644233 / −0.008139686 | 0 / 0 |
| 29126416 / 2 | 16 | 16 / 16 | −0.010106636 / −0.010984888 | 16 / 9 |
| 29126417 / 0 | 21 | 21 / 21 | −0.003518479 / −0.007047558 | 2 / 1 |

The changed wrong margin exceeds the correct margin, ruling out a
single lower bound on that advantage to keep the repair and reject
the changed wrong. No estimate of risk on exact messages is possible
from these four selected signals.

## Path diagnostic

For distance d up to ten, check strict improvement on a path of
ceil(d/2) edits, each correcting one or two errors. Count exact
starts at depth zero. Other path lengths are untested here.
On 29126417/0, the 28th addition by native score on each arm has
a two-step path from four errors. The tenth addition on the native
arm also has a four-step path from seven errors. The path check
uses truth, cannot choose starts and cannot guarantee a useful
winner. On 29126416/2 even truth loses to the incumbent.

## Reproduce

Use B and N from [604cy](novel604cy-results.md#reproduce), including
the 604ab baseline in B. Compare margins within 1e−8 and counts exactly.

~~~sh
P=tests/wid0_integrity
OPENBLAS_NUM_THREADS=1 python3 -B "$P/score604cz.py" "$B" "$N"
(cd "$P" && python3 -B -m unittest test_score604cz test_bound604cq)
~~~

## Next check 604da

Sindri, I01 / R03. For the three changed arm/block comparisons, ask
whether the new word strictly beats the original on both the coherent
digit and projected bit metrics under both first and refined labels,
using the recorded per-symbol finger mask. Require all four differences
above 1e−10 on both repairs and at least one failure on the changed
wrong. Check joint dominance if the test fails. This is a gate
diagnostic only. Keep 29126417/0 open separately.
