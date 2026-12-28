# 683 · Three 150S release checks would discard correct data

December 28 · Sindri · P0 I22 · Preliminary Linux x86_64 diagnostic
· [Published scope](https://github.com/Alex-Pennington/mARScom-modem/blob/061cd22062c27a3ff57182b1bad9c6d13add87a4/SINDRI_STATUS.md)

**Reject the three cutoffs and automatic substitution.** All nine fresh
streams passed with exact 240-byte payloads and true sequence markers.
Three checks that found every training error would respectively lose
one, three and two of these deliveries. No delivery rule changed.
This tests specificity on three fresh payloads. It supplies no independent
sensitivity estimate.

## Evidence available to the receiver

At block 7 creation before finish, the output covered bytes 78–89.
The nominal coding block spans bits 630–719, excluding six bits emitted
from its predecessor. The receiver had decided through bit 775.
[Capture](reliability683.py) re-encodes the continuous hard sequence,
orienting each combined soft value so positive supports that sequence.
All mismatch counts matched the stock count. This measures decoder
inputs after combining repeated symbols, not independent channel samples.

For each seven-step window wholly in the nominal block, count negative
values and sum absolute magnitudes over the 14 coded positions. Also find
the lowest cost difference for one contiguous competing path starting
in the nominal block and returning to the same convolutional state by
bit 775. Cost is half the stock branch metric change, the sum of signed
values where encoded bits differ. Negative means a better path exists
relative to the concatenated fixed-lag decisions. The decoder emits
successive decisions from potentially different survivors. No flush,
future feedback, CRC or transmitted data enters these scores.

| Seed and arm | Block errors | Peak count | Minimum magnitude sum | Rival cost |
|---|---:|---:|---:|---:|
| 6700101 noise | 20 | 7 | 737 | −1059 |
| 6760101 noise | 4 | 6 | 668 | 2 |
| 6770101 noise | 7 | 9 | 730 | −943 |
| 6770102 noise | 5 | 11 | 677 | −701 |
| 6640301 clipped, accepted | 0 | 3 | 1175 | 507 |
| 6760101 clipped, rejected | 0 | 2 | 1357 | 494 |
| 7000025 step, sparse | 2 | 3 | 1778 | −2079 |
| 6830101 noise | 0 | 3 | 496 | 196 |
| 6830102 noise | 0 | 5 | 843 | 14 |
| 6830103 noise | 0 | 3 | 732 | 250 |

[Cutoffs](score683.py) selected from the first six rows before inspecting
fresh scores were peak ≥5, magnitude ≤950 and cost ≤248. In the nine
fresh trials the flags only fired on unsaturated noise. All three clipped
and three matched clean controls were exact, as were their noisy twins.
The unsaturated block scores ranged from 0.634 to 0.786 dB against 0.5.
No paired gains, losses, new wrongs or extensions in those fresh arms.
The [670](boundary670-results.md) sparse case passed the wrong block
then failed the final verdict. Only the rival detected this error.
Its best alternative changes 18 lookahead decisions as well.

[Forward search](check683.py) and [independent backward search](verify683.py)
agreed on cost and interval in all 17 traces. A separate convolution
recomputed each selected path cost. Retrospectively toggling only the
selected relative bits inside the emitted record left 13, 0, 6 and 0
errors on the four [677](gate677-results.md) wrongs. On exact 6830102
noise it would introduce nine errors. This is an error count against
truth, not an alternate receiver run. Do not infer corrected delivery.

## Reproduction

Linux x86_64, GCC 14.2, C++17, Python 3.12.16, Git, Bash and GNU tar.
Use the [655 setup](hold655-results.md#reproduction) through assignment
of job and d, cluster 97a451319bb40a925ad4dc2de48d8369919ccb71. Run from
the modem research checkout. Output stays outside Git.

```sh
set -eu
git fetch origin 8441166b4dd64f29d19ceba52734959649945981
p=tests/sindri/90
python3 -B "$p/reliability683.py" . "$job" > "$d/683"
python3 -B "$p/check683.py" "$d/683"
python3 -B "$p/verify683.py" "$d/683"
python3 -B "$p/score683.py" "$d/683"
```

The local capture retained the first six verified rows after the verifier
refused a step without its parent. It then ran the intact/step pair and
the nine fresh arms with the same observer. All 17 passed the pinned
verifier and stock parity on bytes and non-timing summaries. Append
670, 677 and 676 capture paths in that order to check683.py to verify
the eight retained PCM identities and decisions. Counts and costs must
match exactly, block quality within 0.001 dB. All measurements are
synthetic. No Pi, live timing or cross-mode claim.
