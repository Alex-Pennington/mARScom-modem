# 656 · Correct native endpoint with corrupt D12L payload

December 28, 2026 · Sindri · I21 open · [Frozen comparison](https://github.com/Alex-Pennington/mARScom-modem/blob/7ce8993c095f610135b3defb8e02755ce29603ab/tests/sindri/90/shift656-plan.md) · [Trace driver](shift656.py)

**Preliminary local evidence.** Reject marker displacement as the sole explanation.
All six fading ramps replaced an exact dip with an incorrect 240-byte result per
path. All six retained native EOM bit 1920, the requested WID, interleaver and
valid WID checksum. Both intact and both genuine short messages per path were
exact, with markers at 1920 and 960 respectively. Each of the 16 waveforms
produced one event on each path. File and stream had identical recorded
diagnostics. The two paths share inputs, as do the three shifts for each seed.
These are two independent payload draws. No Pi, application or prevalence claim.

| Seed | Turn at 8 kHz | Ramp bit errors | First–last wrong byte | First differing probe | Ramp minus dip timing |
|---|---:|---:|---:|---:|---:|
| 6560201 | 30486 | 7 | 73–74 | 19 | +0.3682 |
| 6560201 | 31766 | 12 | 217–219 | 20 | +0.3468 |
| 6560201 | 33046 | 18 | 118–132 | 21 | +0.3260 |
| 6560202 | 30486 | 3 | 74 | 19 | +0.3681 |
| 6560202 | 31766 | 11 | 213–216 | 20 | +0.3467 |
| 6560202 | 33046 | 22 | 72–219 | 21 | +0.3272 |

Zero-based byte spans bound errors and can contain correct bytes. Timing is
the difference between native tracker offsets in 48 kHz samples at the first
unequal index, printed at seven decimals before subtraction. All events used
equalization, one decoded block, boundary list [62], 65 probe states and the
same reported data start (37280.7225 internal samples). Ramp re-encode agreement
was 0.98843–0.98891 versus 0.99690–0.99737 for dips. No threshold was selected.

The timing difference followed the phase turn one frame at a time. The error
span moved but did not follow a simple byte translation. The fade channel
varies over time, and the 400-sample turns straddle a probe. A dip changes
amplitude without reproducing the full phase trajectory. The timing association
cannot distinguish a tracking failure from unreliable data symbols. Next pair
probe-crossing and half-frame-later data-only turns on disjoint seeds, retaining
dips and exact controls. Check whether wrong payloads still occur without
a timing change at the crossed probe. Require zero wrongs and no valid losses.

## Reproduce

Linux x86_64, g++ 14.2.0, Python 3.12.16, Git and tar. From this research checkout
use a temporary directory. The program archives the pinned modem tree, applies
the reviewed single-worker instrumentation there and prints final receiver
metadata. It uses the pinned channel and event parser outside the survey queue.
It checks for seed collisions, repeated PCM within seed and control failures.
No raw signal or payload is required in Git.

```sh
set -eu
d=$(mktemp -d)
git fetch origin 8441166b4dd64f29d19ceba52734959649945981
git clone --no-checkout https://github.com/Alex-Pennington/greybeard-pi-cluster.git "$d/c"
git -C "$d/c" checkout --detach 97a451319bb40a925ad4dc2de48d8369919ccb71
job="$d/c/workloads/marscom-modem/sindri-completion-arm64"
python3 -B tests/sindri/90/shift656.py . "$job" > "$d/trace.jsonl"
test "$(wc -l < "$d/trace.jsonl")" -eq 32
python3 -B tests/sindri/90/check656.py "$d/trace.jsonl"
```

Compare integer outcomes exactly and timing differences to 0.0001 sample on the
tested toolchain. Investigate platform differences separately.
