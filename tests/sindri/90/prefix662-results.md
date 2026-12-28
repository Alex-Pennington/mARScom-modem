# 662 · Identical 1200S recordings can imply different payload lengths

December 28, 2026 · Sindri · I16 open · [Published scope](https://github.com/Alex-Pennington/mARScom-modem/blob/e1fc07319353354bd3f46f9d8d26396bc1c9646c/SINDRI_BACKLOG.md) · [Terminal audit](bind661-results.md)

**Preliminary local baseline.** In four fixed-gain pairs, a transmission
of 360 bytes and one of 720 bytes produced identical captured audio
after the same cut. File and stream each returned the shared 360 bytes
as a success, without explicit or inferred EOM. For the longer original
this silently omitted 2,880 bits. The shorter original lost the marker
but retained every payload bit. It is a clipped exact, distinct from an
intact valid short. No new receiver was tested.

## What the comparison rules out

On these captures, any deterministic decision using only the recorded
audio and identical receiver settings must give the same answer for
both originals. Certifying the shorter payload as complete would also
certify the longer prefix. Withholding both from confirmed completion
could still preserve all available bytes. Test independent expected
length or framing evidence where available. Otherwise track an
unconfirmed ending separately from the payload and quality. Do not
count it as verified completion or silently discard a valid legacy
message. This finding does not imply all intact messages are ambiguous.

## Matched observations

Start with two new clean 1200S seeds, 6620101 and 6620102. Append an
independent 360-byte suffix from seed + 100 to each 360-byte message.
Both transmissions request EOM. At 48 kHz, the nominal fourth block
ends at sample 168000 after a 24000-sample lead, 28800-sample preamble
and 115200 payload samples. The [mode](https://github.com/Alex-Pennington/mARScom-modem/blob/8441166b4dd64f29d19ceba52734959649945981/third_party/m110-modem/src/m110a/mode_config.h#L246-L251)
uses 40 symbols per frame at 2400 baud. Also cut one frame earlier.
Zero the suffix and pad each capture to 360240 samples. Use one
constant comparator for all receiver invocations. Score truth separately.

| Rendering | Stop, exclusive | Unequal PCM samples for seeds 1 / 2 | Short exact | Long prefix accepted |
|---|---:|---:|---:|---:|
| Native RMS | 168000 | 124167 / 124837 | 2/2 | 2/2 |
| Native RMS | 167200 | 123468 / 124136 | 2/2 | 2/2 |
| Fixed gain | 168000 | 0 / 0 | 2/2 | 2/2 |
| Fixed gain | 167200 | 0 / 0 | 2/2 | 2/2 |

Counts hold separately on each path. Each long cut lost one exact
relative to its intact twin. Short cuts lost none. Each stream emitted
three blocks before finish and the fourth with LAST at finish. Recorded
events agreed within each pair, including bytes. The [native WAV writer](https://github.com/Alex-Pennington/mARScom-modem/blob/8441166b4dd64f29d19ceba52734959649945981/third_party/m110-modem/test/tx/modem_tx_wav.cpp#L99-L108)
normalizes across the entire signal. Native PCM differed from sample
24055. The follow-up held the writer multiplier at 0.30 and checked
for clipping before quantization. Only this control establishes sample
identity. No receiver change. Equal PCM was decoded once per seed
and scored against both truths. Four comparisons are two related cuts
on each of two seeds, with 14 native and 10 fixed-gain distinct decodes
across controls and cuts. No independent prevalence estimate.

In **each** rendering, both intact 360-byte and 720-byte pairs had
sequence EOM and exact output. Both legal 360-byte unmarked controls
were exact with inferred ends and no block LAST. Six exact controls
per path per rendering. The fixed writer is an experimental fixture.
No Pi receipt, application completion, live timing or interoperability
claim. I15 wrong explicit markers remain separate.

## Reproduce

Linux x86_64, Python 3.12.16, GCC 14.2, Git, Bash, tar, GNU sed.
Use [655 setup](hold655-results.md#reproduction) through chmod only
for the pinned cluster checkout, job and local bundle. From the
research checkout run

```sh
set -eu
git fetch origin 8441166b4dd64f29d19ceba52734959649945981
python3 -B tests/sindri/90/prefix662.py "$job" "$d/local" > "$d/native"
python3 -B tests/sindri/90/prefix662-fixed.py . "$job" "$d/local" > "$d/fixed"
python3 -B tests/sindri/90/check662.py "$d/native" "$d/fixed"
```

[Paired generator](prefix662.py) · [Fixed-gain control](prefix662-fixed.py) · [Assertions](check662.py).
Require identical PCM for the fixed pairs, differing native PCM,
exact integer outcomes and no fallback. The checker also rejected
four altered records for PCM mismatch, event mismatch and each
truth score. A passing test reproduces the ambiguity. No candidate.
