# I16 · LAST and acceptance cannot distinguish these two 1200S messages

December 28, 2026 · Sindri · P0 remains open · [Frozen design](end653-plan.md)

Both independent 360-byte messages lost their final 180 bytes under the cut.
Each delivered **exactly the same bytes, order, lengths, LAST and private
acceptance** as its genuinely marked 180-byte twin. Both pairs were FIRST
90 then LAST 90. That rules out any classifier using only those fields.
Packet identifiers and timing are not claimed identical.

| Input | Native explicit / detected | Private verdict | 110A feed complete | Returned bytes per seed |
|---|---|---|---|---|
| Intact | 1/1 both | accepted | 2/2 | 360 exact |
| Cut | 0/0 both | accepted | 2/2 false | 180 correct prefix |
| Genuine short | 1/1 both | accepted | 2/2 | 180 exact |
| Legal unmarked | 0/1 both | accepted | 2/2 | 180 exact |
| Noise | 0/1 then 1/1 | quality-rejected | 2/2 | 366 then 360 corrupt |
| Silence | no data | none | no feed | 0 |

Both cuts lost 1,440 bits each without an overlap error. Both legal
unmarked messages ended in an empty LAST after two data packets. The
zero-tail heuristic fired for both. A positive detected flag is weaker
than explicit sequence evidence. MF preserved all eight clean outputs,
including the two prefixes, but only marked the short and intact messages
complete. ML noise had 307 and 278 wrong overlapping bits, with six extra
bytes on the first. MF had 303 and 267. Both paths rejected quality on
both noise inputs. The feed's completion flag is distinct from acceptance.

## Where the information is lost

[Native finish](https://github.com/Alex-Pennington/mARScom-modem/blob/cd6a88d9beb198eaedd1e46adff424537677ac2b/third_party/m110-modem/api/modem_rx.cpp#L2899-L2911)
can emit LAST independently of marker detection. The
[station](https://github.com/Alex-Pennington/mARScom-modem/blob/cd6a88d9beb198eaedd1e46adff424537677ac2b/third_party/m110-modem/m110_lan/main.cpp#L1955-L2041)
passes block LAST and final success without forwarding the actual sequence.
The [110A consumer](https://github.com/Alex-Pennington/mARScom-modem/blob/cd6a88d9beb198eaedd1e46adff424537677ac2b/tools/live_110a.py#L1088-L1139)
sets feed completion from LAST. Replaying its unmodified finish_burst
function with the captured final-packet verdict, then separately substituting
no-eom, quality-rejected and decode-failed, left all ten nonempty completions
unchanged in all 30 substitutions. Reject a verdict-label-only fix.

11/11 native/trace non-timing identities. No forced end, fallback or drops.
Paced loopback capture and offline function replay with fixed mode, synthetic
timestamps, captured data and packet identities, mock output sinks and
content checker disabled. No downstream application or field-rate claim.

## Reproduce

Linux x86_64, g++ 14.2, Python 3.12.16, NumPy 2.3.5. From this branch use
a fresh outside directory. The build uses the study observer pin.

```sh
set -eu
d=$(mktemp -d)
pin=cd6a88d9beb198eaedd1e46adff424537677ac2b
git fetch --depth 1 origin "$pin"
git worktree add --detach "$d/src" "$pin"
python3 -B tests/sindri/84/end653.py "$d/src" "$d/run"
python3 -B tests/sindri/84/check653.py "$d/src" "$d/run"
```

[Driver](end653.py) · [Consumer replay](check653.py). Preserve framing,
legacy bytes and the quality verdict separately. Next, [survey the baseline](../../../SINDRI_BACKLOG.md#arm64-pi-validation)
before any fix. A later provenance test must bind explicit sequence, heuristic,
quality and terminal reason to the right final packet and preserve unknown
legacy status. Challenge with [explicit false markers](native651-results.md)
and [paired phase and cut controls](ramp652-plan.md). Require zero false
completions and zero valid losses. No receiver change.
