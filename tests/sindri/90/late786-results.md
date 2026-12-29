# 786 · Release boundaries on late 300S reversals

December 29 · Sindri · P0 I22 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/bb8d6648fe53f1af5b95a526155618ffc750645d/SINDRI_BACKLOG.md)

**Preliminary offline diagnosis.** The [existing interval shadow](report780.md)
could act in window 9 before the record containing the errors.
In two accepted streams, one previously observed and one fresh,
the replay removed 46 and 50 wrong bits respectively at unchanged
EOM 1920. Both stock streams passed record 10 with wrong bytes.
No changed prior delivery, introduced errors, wrong passing payload
records after replay or exact losses on these inputs. No native
correction, live timing or new validation claim.

| Seed | Arm | Stock bytes | Accepted | Payload errors before → after | First changed bit | Window 9 interval |
|---|---|---:|---|---:|---:|---|
| 7850201 | step | 270 | no | 40 → 0 | 1829 | [858,1034) |
| 7850201 | ramp | 270 | no | 57 → 0 | 1804 | [889,1033) |
| 7850202 | step | 240 | yes | 46 → 0 | 1829 | [858,991) |
| 7850202 | ramp | 270 | no | 46 → 0 | 1829 | [890,1036) |
| 7860201 | step | 240 | yes | 50 → 0 | 1829 | [858,1010) |
| 7860201 | ramp | 270 | no | 52 → 0 | 1804 | [890,1040) |
| 7860202 | step | 270 | no | 43 → 0 | 1829 | [858,1006) |
| 7860202 | ramp | 270 | no | 55 → 0 | 1804 | [890,1068) |

All eight intact and dip controls were exact, accepted at 240 bytes
and unedited. The six 270-byte rows had no stock marker. They failed
record 10, then passed record 11 with extra bytes. A replay marker
at 1920 and correct prefix cannot undo a native rejection or validate
the extra data. Keep all six outside the 11-record comparison and
all of this diagnostic separate from the original Pi panel.

At 11 fed blocks, 1946 decisions are available, too few for a full
marker ending at 1952. The native decoder releases record 9 through
byte 225 (exclusive). The shortest interval selected by frozen replay
changes nothing below bit 1800. At 12 fed blocks, 2126 decisions
allow marker detection before record 10. This ordering allows the
repair in principle. Replay recomputes history offline. It cannot
prove a real implementation meets that deadline.

## Reproduction

Use [783 setup](length783-results.md#reproduce), including its pins,
480-sample chunks, sigma 900 and +3900 ms shift. From the checkout run

```sh
python3 -B tests/sindri/90/late786.py . ../cluster783
```

[Driver](late786.py) checks native and observer equivalence, record
concatenation and boundaries, permutation hash, combined inputs and
independent decisions before evaluating frozen replay. Require 16 rows
and the table above. Columns show seed, treatment, native length and
success, releases from record 9 (index, blocks fed, byte bounds, pass,
last), actions (window, bounds, cost, changed decisions, prior edits),
stock and replay marker, stock, replay and introduced payload errors,
first changed payload bit and wrong passing record indices before
and after replay. The latter use stock flags over the 240-byte payload.
Next challenge the 90-position minimum with later, shorter disturbances.
