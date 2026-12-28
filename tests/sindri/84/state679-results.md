# 679 · The equalizer recovers while the 150L sign stays fixed

December 28 · Sindri · P0 I15 · Preliminary streaming diagnostic on Linux x86_64

**Reject acquisition alone and a veto on center-tap reversal.** The same
acquisition state preceded correct and incorrect deliveries within each
matched payload. The center tap reversed even on four exact slow turns.
Keep production unchanged. This study neither repairs I16 missing-marker
completion nor establishes a candidate or population rate.

## Mechanism

The [codec](../../../third_party/m110-modem/src/modem/m110a_codec.h#L872-L903)
uses the first five frames when the first block becomes available. The
[stream](../../../third_party/m110-modem/api/modem_rx.cpp#L2382)
keeps that offset. Frame numbers below are zero-based signal positions,
not callback times. Measure the sign of the mean real projection of 20
probes onto the known reference on each side of the DFE. Track the real
part of feedforward tap 5 after each frame. Compare the full twins of
[652](ramp652-results.md) with fresh seeds 6790101 and 6790102.

| Turn | First negative input / output | First negative center tap | Output positive again | Offset | Accepted exact |
|---|---|---|---|---|---|
| Abrupt | 1 / 1 | 8 | 9 | 4 | 0/4 |
| One frame | 2 / 2 | 9–10 | 9–10 | 4 | 0/4 |
| Eight frames | 5 / 6 | 14–15 | 15 | 0 | 4/4 |

All eight fast turns passed with a corrupt explicit marker. In each case
the first 686 bits had 685 or 686 errors against truth and zero at the
other sign in isolated replay. There is no accepted alternate delivery.
Full and cut captures matched exactly across acquisition, all 16 complex
taps, incoming probes and output symbols through frame 285 on all 14 pairs.
Those cuts add no independent sign trials. See 652 for I16 dispositions.

## Matched returns

On the two fresh 300-byte payloads with an inverted marker at byte 100,
restore the original samples 12, 36 or 76 frames after the step. All six
matched the sustained step through frame four including preamble, gain,
context, DFE and symbol traces. The 12-frame returns both rejected with
span scores 0.369 and 0.544 dB despite finding the false marker. Both
later returns on both seeds passed at the sustained scores 2.534 and
2.415 dB. Each passed 90 then 10 corrupt bytes at 15.040 s of input.
Both seeds delivered all 300 bytes exactly on intact, one-frame dip
and eight-frame turn arms. The 16 fresh streams gave six exact, eight
accepted wrong, two rejected and no extensions. These are constructed
marker cases. They measure no natural false-marker frequency.

On [647](persist647-results.md) the six saved early-step and restored
twins per two seeds (three restores per seed) also matched the sustained
step through frame four. Both normal and both unmarked controls retained
correct prefixes. Distinguish the return at 33.375 (rejected) from
151.375 and 273.375 (wrong accepts). A temporary PCM turn can cause
persistent inversion after the DFE adapts. The sign ambiguity of
[666](horizon666-results.md) was constructed after equalization.

## Reproduction

Use the saved 647 and 652 directories or generate them once with the first
two Python commands. GCC 14.2, Python 3.12.16, NumPy 2.3.5, little endian.

```sh
set -eu
d=$(mktemp -d)
p=tests/sindri/84
s=third_party/m110-modem
test "$(git rev-parse HEAD:$s)" = dcce5acb9f4058e875facc245b8282bd4a29d087
export OPENBLAS_NUM_THREADS=1
python3 -B "$p/persist647.py" "$s" "$d/r647" "$d/s647" > "$d/log647"
python3 -B "$p/ramp652.py" "$s" "$d/r652" > "$d/log652"
python3 -B "$p/state679.py" "$s" "$d/r647" "$d/r652" "$d/state" > "$d/results"
```

[Observer](state679.py) checks 40 retained stream records and symbols
against saved decisions, including recording parity on the first 14.
The remaining stream-only driver skips the separate recording decode.
All 16 new streams matched uninstrumented stream decisions. The local
run used the two driver stages in succession and reused the first 14
captures. No receiver setting changed. Output columns are case, offset,
native and alternate prefix errors, success, sequence, bytes, exact,
span dB, first negative incoming and outgoing probes, return to positive
and first negative center tap. Missing crossings print −1. Compare
integers exactly and dB within 0.001. No paced timing or Pi claim.
