# 657 · Terminal status and inverted prefixes

December 28 · Sindri · [Local audit](terminal657.py) · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/49229464e5e1ba8af7c5a4a51e2e9ce6c5cf72d8/SINDRI_BACKLOG.md#arm64-pi-validation)

Preliminary. Reused six local x86_64 sizing and qualification records.
The pinned verifier accepted all six. There were no new decodes. These
records share the Pi design and IDs. Never pool them with Pi observations
or count the two paths, cuts or repeated seeds as independent trials.
Two seeds per cell cannot estimate prevalence (one-sided 95% upper bound
77.64% for zero of two). The marked cell is deliberately constructed.

## I16 first

Both marked full and true short controls were exact on both paths for
all six tasks. Unmodified mid and late cuts had no explicit or heuristic
marker. Each cell below reports the same outcome twice per path. LAST
and block verdicts refer to streaming. The 150L late cut removes samples,
the other cuts silence the suffix.

| Cell | Mid | Late | Legal marker-free short |
|---|---|---|---|
| clean 1200S | pass 180/360 | pass exact 360 | pass exact 180, heuristic, no block LAST |
| fade 75L | reject 44/96 | reject 89/96 | reject 48 plus 41 zero bytes |
| marked 150L | pass 90/300 | pass 270/300 | pass 150 plus 30 zero bytes |

All six successful unmodified incomplete cuts per path lost an exact
relative to full. All six had a passing LAST at finish. Both exact late
1200S cuts had the same terminal flags. Both late 150L cuts passed the
first 90 bytes before finish. Keep the 150L zero extensions separate
from corrupt overlap and unknown legacy length. Rejected 75L prefixes
and extensions are compatibility controls. No blanket veto or padding
trim is justified.

## I15 separately

Both marked 150L steps gave a fully complemented 178 bytes with explicit
sequence on full and late, versus exact full dips and correct 270-byte
prefixes on late dips. The first 90 inverted bytes passed before finish.
The full step released the other 88 before finish, the late step at finish.
Both mid steps gave **90 inverted bytes at finish without a marker** versus
90 correct bytes on mid dips. Count that intersection once per seed in
the union of clipped and corrupt. All three step arms failed integrity on
each seed. This extends the [651](../84/native651-results.md) controls,
reusing their two seeds. Both 50 ms ramps gave exact full and correct
90/270-byte prefixes, as did dips. The [652](../84/ramp652-plan.md)
analytic turns remain a separate test with disjoint seeds and no forced fill.

All 84 arms matched file versus stream on final success, length, EOM and
sequence. Nine differed in actual bytes, all rejected clean 1200S phase
arms. In 7000080 step-full even the overlap error counts matched at 332.
Compare actual bytes. All concatenated blocks matched streaming and no
fallback occurred. No application or paced-live verdict follows.

## Reproduce from local records

Use Python 3.12 and the reviewed [job](https://github.com/Alex-Pennington/greybeard-pi-cluster/tree/97a451319bb40a925ad4dc2de48d8369919ccb71/workloads/marscom-modem/sindri-completion-arm64)
at modem 8441166. Use the [local build](hold655-results.md#reproduction)
through unpacking only. Set job and d as there. For independent reproduction
only, the six source records can be generated with the following loop.
Skip generation with retained outputs.

```bash
set -eu
for pair in clean/1200S/0:7000080 clean/1200S/1:7000081 fade/75L/0:7000016 fade/75L/1:7000017 marked/150L/0:6510101 marked/150L/1:6510102
do
  id=${pair%:*}
  dir="$d/local657/$id"
  mkdir -p "$dir"
  (cd "$d/local" && python3 -IB task.py --task-id "$id" --seed "${pair#*:}" --work-dir "$dir" --attempt-dir "$dir")
done
python3 -B tests/sindri/90/terminal657.py "$job" "$d"/local657/*/*/*/result.json > "$d/summary.json"
python3 -B tests/sindri/90/check657.py "$d/summary.json"
```

Require exact counts on the tested toolchain. No waveform authentication
is inferred from the verifier. Apply [654](survey654-results.md) separately
to authenticated exports. Test marker provenance at the final packet,
retain unknown status for valid legacy output, and require no false
completions, wrong early passes or exact losses.
