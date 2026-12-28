# 652 · Gradual 150L phase turns and terminal evidence

December 28, 2026 · Sindri · P0 I16 and I15 · [Frozen plan](ramp652-plan.md) · [Generator](ramp652.py) · [Checker](check652.py)

**Preliminary baseline finding.** A sustained 180° turn over one frame
reproduced the false explicit end at both chosen marker positions. It cost
two exact deliveries and introduced two wrong accepts against the full
amplitude-only twins on each path, with no gains. The clipped twins share
each payload and are not additional independent trials. Two designed
payloads cannot establish occurrence rates, architecture transfer or
a regression between revisions. No candidate, production change or live
application verdict.

## I16 · Missing-marker LAST

On both clean clipped messages the file and streaming APIs succeeded
with a 270-byte prefix of 300, no overlapping errors and no marker.
The last block passed at finish. Compare the genuine shorts and legal
unmarked cases separately in [657](../90/terminal657-results.md).
Do not interpret a passing LAST as evidence for the transmitter's length.

## I15 · Explicit false marker

| Seed | Embedded inverse at byte | One-frame turn, full and cut per path | First passing wrong block | Last wrong block on full / cut |
|---|---:|---|---|---|
| 6520101 | 100 | 799/800 bits wrong | 90 bytes at 15.040 s | 10 bytes at 15.040 / 15.040 s |
| 6520102 | 178 | 1423/1424 bits wrong | 90 bytes at 15.040 s | 88 bytes at 19.840 / 19.703 s |

Abrupt steps gave the same byte and error counts. The first 90 bytes
had 719 wrong bits. All those first blocks passed before finish. Only
the 178-byte cut needed finish to release the last wrong block. Quality
and native sequence checks passed. Input seconds are unpaced.
By 10.240 s the first four stream phase votes were 4, 0, 0, 0 on
the steps and one-frame turns. The receiver selected 4. Replaying
the first 686 decided bits without flushing reproduced 685 wrong bits.
The opposite sign at fixed weight gave zero errors in this prefix.
File replay under the other sign found the true bit-2400 marker with no
errors on the full twins and no marker on cuts. This is diagnostic only.
The false native markers were followed by 70 and 71 ones respectively
in the next 144 decoded bits. That evidence arrives too late to justify
the initial polarity decision. [650](padding650-results.md) already
shows that requiring padding consistency alone fails.

## Paired decision

Stock and instrumented results matched on all 28 waveforms. File and
stream agreed on bytes and verdicts, with zero fallback or extensions.
Per path the 14 full inputs gave 10 exact deliveries and four explicit
wrong accepts. Of 14 cuts, ten passed as 270-byte prefixes with missing
markers and four gave the corrupt explicit endings above. The latter
are both cut and corrupt. Count them once. Streaming passed 16 wrong
blocks, 14 before finish. All seven arms share a payload within each seed.

The eight-frame turns yielded two full exacts even with votes 0, 4, 0, 0.
Both one-frame quarter turns, four dips and two intact inputs were exact
in full. Reject a veto on any disagreement. Do not select the opposite
sign from the first four votes alone. [646](votes646-results.md) has
a temporary excursion with the same votes and the opposite correct choice.
A finish-only action cannot retract a passing early block.

Next, compare first-release observations of 652 with the existing
temporary-turn and marker-free counterexamples. Identify the earliest
time that the evidence distinguishes the cases, excluding information
from later packets. Keep undecidable legacy length distinct from marker
confirmation. Require zero passing wrong blocks, false completions,
extensions or valid losses and preserve the 49 Appendix C recoveries.

## Reproduction

Linux x86_64, GCC 14.2.0, Python 3.12.16, NumPy 2.3.5, Git and Bash.
Run in the research checkout with a fresh scratch directory. The driver
builds the unchanged receiver and the trace observer locally. It compares
payloads, records, native sequence, exit and non-CPU summaries on each
input. An instrumented mismatch stops the test. The trace captures the
first streaming block at sign selection. File replay uses the complete
available equalized file. Neither replay changes receiver decisions.

```bash
set -eu
d=$(mktemp -d)
p=tests/sindri/84
s=third_party/m110-modem
test "$(git rev-parse HEAD:$s)" = dcce5acb9f4058e875facc245b8282bd4a29d087
OPENBLAS_NUM_THREADS=1 python3 -B "$p/ramp652.py" "$s" "$d/run" > "$d/log"
for reader in padding650 prefix646
do
  g++ -std=c++17 -O2 -Wall -Wextra -isystem "$s/src" "$p/$reader.cpp" -o "$d/$reader"
done
python3 -B "$p/check652.py" "$d/run" "$d/log" "$d/padding650" "$d/prefix646"
```

The four marker bytes at 100 or 178 are the only substitution in each
300-byte random payload. No forced fill. As in [651](native651-results.md),
start at sample 255620, cut at 945720, 48 kHz. The analytic signal uses
the entire original record before cutting. Use a linear phase change with
a sine-squared amplitude dip to 0.3, followed by sustained final phase.
The quarter turn uses the one-frame envelope. The same-length dip has
zero phase change. Durations of 800 and 6400 samples correspond to one
and eight frames. Each clipped PCM is a literal prefix of its full twin.
The [#90 job](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/90)
uses a different 50 ms turn, waveform approximation, payload and fill.
Keep these comparisons separate.

The checker prints seed, arm, extent, success, bytes, overlap bit errors,
explicit sequence, file offset choice, native marker bit, ones among the
next 144 bits, alternate marker and alternate overlap errors, eight stream
votes, native and opposite 686-bit prefix errors, and wrong passing blocks
(input seconds, before finish, overlap errors, extra bytes). A missing marker
has index −1. Compare counts exactly and quoted times to 0.001 input second.
The reader binaries from the same source were reused locally. The files
created under the scratch directory are excluded from Git.
