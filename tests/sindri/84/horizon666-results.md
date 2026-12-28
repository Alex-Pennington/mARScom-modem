# 666 · A temporary turn can match a sustained inversion for 76 frames

December 28 · Sindri · Preliminary I15 evidence · [Plan](https://github.com/Alex-Pennington/mARScom-modem/blob/8d8c52b9586beed7677954ac765e6269850a3595/tests/sindri/84/horizon666-plan.md)

**Reject the early sign veto and automatic reversal.** A run of ten opposing
frames separated the retained blocks but falsely flagged ten exact prefixes
on two new codec payloads. No change to receiver decisions. This is a
diagnostic failure, with no new API regression, Pi claim or rate estimate.

## Saved stream inputs

[646](votes646-results.md), [647](persist647-results.md) and
[652](ramp652-results.md) gave 22, 22 and 28 first blocks. Exclude two
647 file fallbacks. All 72 native 686-bit replays matched the stream records.
Deduplicating identical first 11,520 symbols left 52 inputs. The 14 full/cut
pairs in 652 collapse to 14 blocks. 646 clean, late frame 300 and cut also
match within seed, as do clean and cut in 647. The first block alone cannot
settle missing-marker completion (I16). The four genuine unmarked controls
also had correct prefixes and no opposition.

After five native decision frames, measure negative normalized real probe
projection relative to the chosen sign through frame 285. Among 35 distinct
exact native prefixes the longest opposing run was nine. Among 17 inverted
prefixes (685–686 wrong, zero at the other sign), the shortest maximum was
142. Ten was the earliest separating **run length** in this sample.
The tenth consecutive opposition landed at zero-based frames 14, 17, 18
and 19 on 1, 2, 10 and 4 blocks respectively. These include three rejected
647 inversions. The 14 other distinct inverted blocks passed wrong bytes.
The two 652 steps crossed at 18, both one-frame turns at 19. Both eight-frame
turns had only nine consecutive oppositions. These are symbol positions.
The first block was available at 10.240 s on 652, before the first wrong
release at 15.040 s. No earlier streaming callback is assumed. Full and cut
turns share the same first evidence, regardless of later explicit false EOM.

## Disjoint controls

Each seed has two unchanged sign controls and ten whole-frame excursions.
Hold demapping weight at +2 dB. Both signs decode the same input separately.

| Positive interval starting at frame 8, end exclusive | Cases | Native prefix errors | Other sign errors |
|---|---:|---:|---:|
| No excursion, either control polarity | 4 | 0 | 686 |
| 20, 28, 36, 52, 76 | 10 | 0 | 686 |
| 100 | 2 | 65–69 | 591–602 |
| 144 | 2 | 336–361 | 340–349 |
| 200 | 2 | 552–564 | 126–138 |
| 264, 288 | 4 | 686 | 0 |

The flag fired at frame 17 on every excursion. On **each seed**, the
76 and 288 cases have identical complex symbols through frame 75 including
data and probes. They require opposite signs. Thus no decision based solely
on those 76 frames can always select the correct one. This bound does not
imply frame 76 suffices. The 281-frame majority chose correctly on all 18
single-exact cases here, but six other cases had no exact global sign.
[648](majority648-results.md) already falsifies majority with crossed
disturbances. Keep I15 open. Next inspect acquisition and equalizer state
before the first five probes on actual waveform twins, testing for evidence
unavailable to this post-equalization comparison. Require zero wrong passes,
false completions, extensions and valid losses.

## Reproduce

Linux x86_64, GCC 14.2, Python 3.12.16, NumPy 2.3.5. Use the retained output
directories from the linked studies in order. For a fresh checkout the first
three commands below regenerate those synthetic captures. This analysis
reused the captures. Keep all outputs in scratch.

```sh
set -eu
d=$(mktemp -d)
p=tests/sindri/84
s=third_party/m110-modem
test "$(git rev-parse HEAD:$s)" = dcce5acb9f4058e875facc245b8282bd4a29d087
export OPENBLAS_NUM_THREADS=1
python3 -B "$p/votes646.py" "$s" "$d/r646" "$d/s646" > "$d/log646"
python3 -B "$p/persist647.py" "$s" "$d/r647" "$d/s647" > "$d/log647"
python3 -B "$p/ramp652.py" "$s" "$d/r652" > "$d/log652"
g++ -std=c++17 -O2 -Wall -Wextra -isystem "$s/src" "$p/horizon666.cpp" -o "$d/read"
python3 -B "$p/check666.py" "$d/read" "$d/r646" "$d/r647" "$d/r652"
```

[Reader](horizon666.cpp) · [Checks](check666.py). Compare integer results
exactly on the stated platform. The standalone reader with `--controls`
needs no captures. The interventions bypass RF, synchronization, tracking,
acceptance and finish. No independent waveform trials are implied.
