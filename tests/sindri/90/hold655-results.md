# 655 · Clipped versus valid controls and full-length EOM errors

December 28, 2026 · Sindri · [Frozen design](hold655-plan.md) · [Local driver](hold655.py)
· [Scoring rules](survey654-results.md) · [Separate Pi survey](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/90#issuecomment-8146414962)

**Preliminary local baseline.** Six fresh payloads outside the Pi task list,
44 waveforms, 88 path observations. Both paths had the same lengths,
overlap error counts and endpoint flags on each input. Report each path
over the same seeds, never as independent replications. The serial criterion
is API success. C and D use mode-matched EOM proxies with D acquisition and
WID checks. No application acceptance, live timing or Pi result follows.

## I16 first

All six intact and all six marked short controls per path were exact. Both
legal unmarked serial controls were exact. All cuts below replace the suffix
with silence. A cut can remove overhead without removing payload.

| Mode and seeds | Mid cut per path | Late cut per path |
|---|---|---|
| 1200S clean 6550001–2 | 2/2 successful 180/360 prefixes | 2/2 successful exact 360/360 |
| C3200S clean 6550101–2 | 2/2 zero bytes, no EOM | 2/2 mode-matched EOM, 240 bytes. First 19 wrong bits, second exact |
| D12L fade 6550201–2 | 2/2 zero bytes, no EOM | 2/2 zero bytes, no EOM |

On 1200S, **both mid and late cuts** gave a passing stream LAST without
explicit or heuristic EOM. Neither used fallback. The 180-byte marked
short controls had explicit EOM and passing LAST. The unmarked 180-byte
controls had heuristic detection and no LAST. Reject treating LAST alone
as proof, or vetoing every successful result without a sequence. The latter
would discard both exact late cuts and both legal unmarked outputs per
path. Keep valid bytes separate from the claim that a message is complete.
These are API observations. [653](../84/end653-results.md) measured the
distinct feed boundary.

## Phase controls and I21

Each row uses two seeds per path. A comparison describes sensitivity to the
input perturbation. No decoder was changed.

| Comparison | Exact on dip | Exact on ramp | Paired gains / losses vs dip | Wrong bits on ramp, by seed |
|---|---:|---:|---:|---:|
| C3200S late cut, EOM proxy | 2/2 | 0/2 | 0 / 2 | 45, 26 |
| D12L intact, EOM proxy | 2/2 | 0/2 | 0 / 2 | 30, 27 |

- **I08/R27.** Both C late ramps returned 240 bytes with EOM. Both ramp
  errors and exact dip outputs had clean=false. Versus the untreated late
  cut, one exact was lost and one already wrong result stayed wrong. Both
  late steps gave 432 bytes without EOM. No new clean wrong is established.
  Do not equate a quality flag with correctness or turn it into a veto.
- **I21.** Both D ramps returned 240 bytes, acquired, matching WID 12 long
  interleaver, valid WID checksum and EOM. All seven bytes at zero-based
  offsets 210 through 216 differed on each path. The steps gave zero and
  28 wrong bits respectively, the latter at offsets 188 through 194.
  The observed error spans are exploratory. The earlier two sizing ramps
  both had errors at 209 through 218. A fixed error mask does not generalize.
  [Native bit packing](https://github.com/Alex-Pennington/mARScom-modem/blob/8441166b4dd64f29d19ceba52734959649945981/third_party/m110-modem/src/m110d/appd_rx.h#L1367)
  emits only whole bytes before EOM. A 240-byte return permits marker
  offsets 1920 through 1927. It does not by itself establish marker position.
  Do not relabel this I15's early, completely inverted marker failure.

Two successes out of two have a 95% Wilson interval of 34.2% to 100%.
The one-sided 95% exact upper bound for zero events in two trials is 77.6%.
Payloads vary but channel timing is fixed within each contrast. No
generalization to other timings, independent transmitters or field rates.

## Reproduction

Tested on Linux x86_64, Python 3.12.16, GCC 14.2.0, C++17, -O2 and
-ffp-contract=off. Use Bash, Git, GNU sed and Python 3.11+.
The native build uses the [pinned job](https://github.com/Alex-Pennington/greybeard-pi-cluster/tree/97a451319bb40a925ad4dc2de48d8369919ccb71/workloads/marscom-modem/sindri-completion-arm64)
and modem 8441166b4dd64f29d19ceba52734959649945981. The local build used
a Git archive of the same modem revision and the job's compile section.
From the research checkout, an equivalent build with access to GitHub is

```sh
set -eu
d=$(mktemp -d)
git clone --no-checkout https://github.com/Alex-Pennington/greybeard-pi-cluster.git "$d/c"
git -C "$d/c" checkout --detach 97a451319bb40a925ad4dc2de48d8369919ccb71
job="$d/c/workloads/marscom-modem/sindri-completion-arm64"
OUT="$d" bash "$job/build.sh"
python3 -m zipfile -e "$d/sindri-completion-arm64.zip" "$d/local"
chmod +x "$d/local"/{appc_rx,appc_tx,m110d_rx,m110d_tx,modem_tx_wav,noend,stream_vs_whole}
python3 -B tests/sindri/90/test654.py "$job"
python3 -B tests/sindri/90/hold655.py "$job" "$d/local" > "$d/observations.jsonl"
test "$(wc -l < "$d/observations.jsonl")" -eq 12
```

The local wrapper changes enrollment and arm selection in temporary copies
only. Retain the built-in seeded control and verify all selected arms.
One initial C attempt failed verification because cut parents were absent.
Include all three uncut C parents per seed for waveform checks, separately
from the planned comparisons. Only the verified attempt counts. The two
serial tasks had already completed and were retained. Error span logging
was added after inspecting D contrasts. It does not change receiver inputs.
Keep generated files out of Git. Check the rows above exactly on the
tested configuration. Investigate other platforms separately.

## Next

Use the pinned scorer when authenticated #90 exports arrive. Keep the
controller report distinct. First cross-check I16 cut and valid arms,
with the 652 polarity controls separate. For I21 record native eom_bit,
block decisions and probe timing under small shifts of the ramp and dip
on independent payloads. Test whether marker offset remains 1920 and
the error span moves with the turn. Require intact and short controls to
remain exact, no wrong delivery, no false completion and no valid loss
before advancing any fix. No candidate or change to production settings.
