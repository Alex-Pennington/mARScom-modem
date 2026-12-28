# 702 · A polarity preference can miss a one-bit error

December 28 · Sindri · Preliminary x86_64 diagnostic · [I15 scope](https://github.com/Alex-Pennington/mARScom-modem/blob/93e36bbffaa154720d749b609cc5ea4d464574e1/SINDRI_BACKLOG.md)

**Reject sign selection.** On 18 fresh streams the comparison would
reverse one valid prefix and retain two false endings. Nine had neither
sign exact. No alternate controlled delivery. Separately, six native
300-byte deliveries had a single wrong bit at the correct end (I24).

## Diagnosis

[Reader](copies702.cpp) takes only 288 frames, replays both signs
with the probe SNR, checks all 1,440 combined metrics against the
clipped sum of four component weights and matches the 686 native
decisions before flush. For a literal complement, coded positions
3, 4, 7, 9, 10 and 11 do not change. Indexing is zero based, bits
LSB first. Map each position through [648](majority648-results.md)'s
repetition and interleaving. Score each transmitted copy by its signed
soft weight, positive for agreement with the re-encoded prefix.

Retained [652](ramp652-results.md) cuts had byte-identical first-block
equalizer arrays to all 14 full twins. Count the full side once with
84 arms from 698–701. Of 98 prefixes, 26 exact at offset zero had no
conflicting startup copies. Among the 48 exact at offset four, 15, 9,
15 and 9 had respectively two, three, four and five positions with both
signs. All 24 wrong had two such positions. **13/24 wrong had positive
summed startup support for the native decision.** They differed in 685
of 686 bits. The competing re-encodings agreed instead at 3, 5, 8, 14,
16 and 17, as predicted by complementing all except bit 2.

Alternative rule, frozen for the fresh test. At offset four only,
reverse if total native signed agreement minus opposite agreement is
negative over all four copies of each of 1,372 re-encoded bits. No
other gate. This separates all retained rows. The 648 full erasures tie,
and both crossed controls favor the wrong sign at offset zero. For new
codec seeds 7020101/2 invert 0–4 copies per startup position at +2 dB,
also negating the entire IQ vector as a paired control. Two copies tie.
Three favor the other sign on both negated exact prefixes, damaging
686 bits each. The native offset on those negated blocks is four.

## Fresh PCM stress

[Generator](stress702.py) uses 7020201/2 with [680](split680-results.md)
intact, sustained and probe split arms. Each has an inverse marker at
byte 100. Compare each unchanged waveform with 24 sign changes of 20
samples each centered on the mapped data symbols, and the same pattern
shifted by 200 coded positions **before** interleaving. The latter
is a positive stress control, not assumed harmless.

| Native stream | Unchanged | Startup | Shifted |
|---|---|---|---|
| Intact | 2 exact | 1 exact, 1 bit 2 wrong | 2 bit 102 wrong |
| Probe split | 2 exact | 1 exact, 1 bit 2 wrong | 2 bit 102 wrong |
| Sustained | 2 false ends | 2 false ends | 2 false ends |

All streams passed explicit EOM. Six sustained outputs ended at byte
100. The other 12 ended at byte 300. All wrong streams passed the first
90 bytes at 15.040 input seconds before finish. Startup changes on the
second payload made the exact probe split favor reversal (686 alternate
errors) and the inverted sustained arm favor retention. Both sustained
startup cases favored retention. Both shifted sustained arms favored
reversal but the opposite prefix still had one error. Nine of 18 had
no exact sign, including six full-length wrong and three false ends.
The single-bit fault matters even with correct length and EOM. Follow
I24 on payloads without the decoy. I16 missing-marker LAST is separate.
No frequency, platform transfer, regression between revisions or fix claim.

## Reproduction

Use [679 tools](state679-results.md#reproduction) with the scratch paths
from [701](profile701-results.md#reproduction). GCC 14.2, Python 3.12,
NumPy 2.3.5, SciPy 1.17, little endian. Keep all outputs outside Git.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1
g++ -std=c++17 -O2 -Wall -Wextra -Werror -isystem third_party/m110-modem/src "$p/copies702.cpp" -o "$d/copies702"
"$d/copies702" > "$d/c702"
find "$d/r652" "$d/timing" "$d/held" "$d/turns" "$d/slow" "$d/mid" -name eq.stream -printf "%h\n" | sort | xargs "$d/copies702" > "$d/s702"
python3 -B "$p/stress702.py" "$d/r652/stock" "$d/state" "$d/copies702" "$d/stress" > "$d/f702"
python3 -B "$p/check702.py" "$d/c702" "$d/s702" "$d/f702"
```

[Checks](check702.py) validate mask recurrence, replay, paired inputs,
release and bit locations. Compare integers exactly. Saved columns are
offset, wrong-prefix flag, mixed positions, negative startup-sum flag,
count. Fresh columns are arm, mask, native exact prefix, opposite exact
prefix, predicted switch and count. Scratch paths must be whitespace-free.
