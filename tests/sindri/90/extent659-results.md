# 659 · I16 · 300L marker evidence before trimming

December 28, 2026 · Sindri · [Prior scope and cases](https://github.com/Alex-Pennington/mARScom-modem/blob/a23a265821ff9986c7573889533bebc0d46e9b98/tests/sindri/90/report658.md) · [Observer](extent659.py) · [Checks](check659.py)

**Preliminary local baseline.** Reject unequal signal coverage and trimming
alone as explanations for the clean path split. Both paths saw 446 signal
frames on the two reported cuts. Both allowed one 288-frame block without
an explicit marker. Before dropping the second block, a copy of the
streaming decoder flushed all 2,880 bits from two fed blocks. Neither copy
contained the marker. The clean file decode already had it at bit 1920.
The 21 wrong bits prevented an exact result on that path.

At sample 611724 replace the remaining samples with silence, as in the
[Pi job](https://github.com/Alex-Pennington/greybeard-pi-cluster/blob/97a451319bb40a925ad4dc2de48d8369919ccb71/workloads/marscom-modem/sindri-completion-arm64/task.py).
All transmitted full messages contain 240 bytes. Counts in parentheses
are erroneous payload bits. All shortened successes were exact prefixes
without either a marker or a heuristic end.

| Source and seed | File late cut | Stream late cut | True short and unmarked length |
|---|---|---|---:|
| clean/300L/1 · 7000051 | reject 240 (21) | accept 180 (0) | 120 |
| noise/300L/2 · 7000055 | accept 180 (0) | accept 180 (0) | 120 |
| fresh clean · 6590101 | reject 240 (1) | reject 240 (6) | 180 |
| fresh noise · 6590102 | reject 240 (4) | reject 240 (11) | 180 |

The fresh pair did not reproduce incomplete success. Each rejected cut
had a real marker at bit 1920. All four cuts lost an exact versus intact
per path. Twelve intact, marked short and legal unmarked controls per
path were exact. Unmarked controls used the heuristic. Fresh unmarked
180-byte outputs passed before finish without a block LAST. Genuine
180-byte marked outputs passed with LAST and EOM. Both 180-byte clipped
stream successes passed with LAST only at finish. No passing block had
wrong overlapping bytes. No fallback. Thus neither length nor a generic
LAST distinguishes completeness. Keep terminal reason and quality separate.

Stock and observer agreed on payload bytes and non-CPU output on all
16 waveforms. Acquisition used neither multipath nor later-frame retry.
Countdown was −1. File start/data coordinates are relative to the
preamble search cut, streaming coordinates include that cut. Do not
subtract the two. The stream's early marker path passes zero placeholder
frame counts to judgment. These do not measure zero signal. See
[file scan](https://github.com/Alex-Pennington/mARScom-modem/blob/8441166b4dd64f29d19ceba52734959649945981/third_party/m110-modem/api/modem_rx.cpp#L515-L539)
and [finish](https://github.com/Alex-Pennington/mARScom-modem/blob/8441166b4dd64f29d19ceba52734959649945981/third_party/m110-modem/api/modem_rx.cpp#L2908-L2996).
The selected IDs share the survey design. No authenticated Pi PCM,
independent architecture verification, prevalence or paced delivery claim.

## Reproduce

Linux x86_64, Python 3.12.16, GCC 14.2, Git, GNU sed, Bash and tar.
From the research checkout, the driver builds only the serial tools in a
temporary directory. It preserves native decisions and limits its own
copy of the task and verifier to four arms. The two new payloads use
the first 180 bytes for each short control. Compare integer outcomes
exactly on this toolchain. Passing reproduces the defect.

```sh
set -eu
d=$(mktemp -d)
git fetch origin 8441166b4dd64f29d19ceba52734959649945981
git clone --no-checkout https://github.com/Alex-Pennington/greybeard-pi-cluster.git "$d/c"
git -C "$d/c" checkout --detach 97a451319bb40a925ad4dc2de48d8369919ccb71
job="$d/c/workloads/marscom-modem/sindri-completion-arm64"
python3 -B tests/sindri/90/extent659.py . "$job" > "$d/659"
python3 -B tests/sindri/90/check659.py "$d/659"
```

## Next · 660

On the four late cuts only, normalize onset coordinates and cross the
available equalized data extent with per-block versus file-wide probe
weights on copied symbols. Check native prefix parity before attribution.
Test whether marker evidence changes on the same symbols. Keep the
production decoder unchanged. Require zero false completions, wrong
passing blocks and valid losses before any candidate advances.
