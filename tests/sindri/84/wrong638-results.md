# I17 · 638 · Short live decode accepts 360 of 512 bytes without a marker

**December 27, 2026 · Sindri · Preliminary, P0 open. Keep short rejected.**
[Plan before outcomes](https://github.com/Alex-Pennington/mARScom-modem/blob/ec70f440f0f6b5d9fccf14c0c806bd9859b0b04d/tests/sindri/84/wrong638-plan.md)
and [input provenance](wrong638-prep.md). The [ARM report](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/31#issuecomment-8026147889)
identified the live wrong accept. This independent local x86_64 regeneration
reproduces the classification. Original ARM clean and rendered hashes,
messages and traces are unavailable, so its mechanism remains unverified.
This is panel V plus small synthetic controls, outside H and WID 0.

## Matched outcomes

Strict exact requires the complete expected bytes and end marker. The
station can deliver exact bytes with a rejected quality verdict. Each
cell gives stock → short. A newly wrong accept is a complete accepted
message with an inexact payload that stock did not accept wrong.

| Receiver and inputs | Strict exact | Accepted exact | Accepted wrong | Exact gains / losses |
|---|---:|---:|---:|---:|
| MF selected fade, 1 | 0 → 0 | 0 → 0 | 0 → 0 | 0 / 0 |
| ML selected fade, 1 | 0 → 0 | 0 → 0 | 0 → 1 | 0 / 0 |
| MF fresh fades, 2 | 0 → 2 | 0 → 0 | 0 → 0 | 2 / 0 |
| ML fresh fades, 2 | 0 → 2 | 0 → 1 | 0 → 0 | 2 / 0 |
| MF clean twins, 3 | 3 → 3 | 3 → 3 | 0 → 0 | 0 / 0 |
| ML clean twins, 3 | 3 → 3 | 3 → 3 | 0 → 0 | 0 / 0 |

One shared noise input, zero acquisitions delivering bytes or false
completions in the four native arms. No extra bytes, fallback or recorded
drops. All 28 native versus trace pairs agreed on the prespecified
non-timing fields. Every signal matched native bytes and verdict to a
unique trace judgment using quality rounding for MF. For fresh1 fade MF,
stock selected its second acquisition and short its first. Their final
alignments differ. The other 11 signal/profile pairs matched acquisition,
grid steps and first 4,320 input symbols within profile.

ML on-time exact at the study's 2 s deadline, independent of acceptance,
was 3/3 → 3/3 clean, 0/1 → 0/1 selected and 0/1 → 1/1 timing-valid fresh
(fresh2, short +220 ms past input end, quality rejected). Each native
fresh1 arm had one producer starvation, and stock noise had invalid timing.
Exclude those times even though the fresh1 trace timed successfully.
The one accepted fresh ML gain therefore lacks valid native timing.
This sample cannot estimate population rates.

## Mechanism and alternative explanations

- Q401-fade ML stock and short both start at 1930, data at 30730,
  countdown 2, step −1 at frame 88. The observed symbol streams match.
  Stock rejects 360 bytes with 846 overlap errors. Short returns exactly
  the first 360 bytes, **zero overlap errors and 152 missing bytes**.
  The hypothesized full-length wrong acceptance at a good marker fails.
- Short uses 14 pre and 14 post taps around the cursor. Replaying the
  quantized soft decisions from passes 1–4 gives 323/309/296/293 wrong
  payload bits and 3/2/2/2 wrong marker bits **before** truncation. On
  pass 4 the first wrong payload bit is 2894 (zero-based), all 293 lie
  in block three. Marker offsets 28 and 31 are wrong. Hard sign conflicts
  with the truth code are 42, 1 and 216 by block through the marker,
  excluding 572 zero reliabilities. Full traceback over three blocks
  still yields 331 payload and two marker errors. Longer traceback alone
  fails this control. The post-capture signed cost comparison in the
  checker is through the marker only. Paths can finish in different
  states, so this diagnostic cannot prove an optimal decoding path.
- Recounting probe coherence from 194 full frames gives last qualifying
  index 84 and extent 85. The [no-marker finish](https://github.com/Alex-Pennington/mARScom-modem/blob/4293d72c332445a03887b10cc13cab26ef305287/third_party/m110-modem/api/modem_rx.cpp#L2836-L2919)
  retains floor((85 + 4) / 30) = 2 complete blocks of 180 bytes. The
  third block would require extent 86. The retained prefix passes
  9.268 vs 7.75 dB overall and 9.393 vs 8 dB worst block. No sequence
  or heuristic marker is present. Fresh1 short ML has extent only 78
  yet decodes a real marker and all 512 bytes. Extent alone cannot decide
  completion.
- The progressive records are 170, 180 and 10 bytes. The last ten
  finish the good prefix but are scored on the newly decoded third
  block at −5.758 dB. Its advisory failure is followed by a passing
  zero-byte terminal record for block index 1. The host sends LAST
  and [rx_end](https://github.com/Alex-Pennington/mARScom-modem/blob/4293d72c332445a03887b10cc13cab26ef305287/third_party/m110-modem/m110_lan/main.cpp#L703-L745)
  prioritizes final success over earlier below-gate status. The private
  verdict is accepted with a negative quality reading. The log and
  [pinned scorer](https://github.com/Alex-Pennington/greybeard-pi-cluster/blob/2297da12d052a861427c5309ec6fdec8434dc7dd/workloads/mars-suite/m110a-study/score.py#L212-L266)
  separate LAST from actual EOM. This extends [I16](cut637-results.md)
  to an intact faded waveform. An advisory veto alone misses I16's six
  clipped prefixes that passed every reported gate.
- MF short instead has a true marker at 4096 but 349 wrong bits, also
  starting at 2894. It rejects on minimum −3.923 vs 8 dB. Stock MF
  rejects 360 bytes with 863 overlap errors after a shorter retry.
  For fresh2 fade both stock paths have true markers with 1,397/1,396
  wrong payload bits and reject. Short repairs both payloads but still
  fails the block floor (7.660/3.788 dB MF/ML). Marker presence alone
  is insufficient for payload integrity.

## Reproduction and limits

Follow the [frozen setup](wrong638-plan.md), then run from the scratch
directory with the same R and PATH. These checks only read captures.
The checker stops on changed named signatures. Timing and costs vary.

```bash
g++ -std=c++17 -ffp-contract=off -fno-fast-math -O2 -I638-exp/third_party/m110-modem/src "$R/tests/sindri/84/check638.cpp" -o 638-run/check638
python3 -B "$R/tests/sindri/84/analyze638.py" 638-run 638-prep >638-run/check.json
```

[Checker](analyze638.py) · [Viterbi and independent extent replay](check638.cpp).
All 24 signal captures matched the study decoder on their selected
pre-finish inputs, including separate shorter recording retries when
present. All 12 short captures matched pass-4 soft inputs byte for byte.
For comparison with future receipts these are synthetic Q401 SHA-256s.

| Input | SHA-256 |
|---|---|
| Payload | `f060e88605288d3125fefabf58f2facf7d992b4a3bc3a91256f0909585ca9f4f` |
| Clean WAV | `400bc66bb6f13c8e91801cc2f15e32b0d29bec18726497c3617ed13abb81b7c3` |
| Rendered WAV | `4b02546a2cb23b0e084c036f4a6528770054080f80bee948980a0894b840e475` |
| ML PCM | `c1935abfd75e0c67fc08a0553543860a54b38140fb6b33f31b0775c565abc494` |
| MF IQ | `e26e8fa7d980f08edc047fe6907a66460163bd631413f0ce540c7f6133dcab86` |
| FIR | `1ebfc434c95f92525ac368f20e54817e96b1abc1f50036c93ac5f95c8e1da641` |

Stock, observer and short source trees are respectively
`e810e7e8c601b1d6c73e682f5094c9a25cc4f1f4`,
`d1dc93e07d24f4df0c3948f2fcba9b740cc58173`,
`c873247c8a7abb81ff04c8458ee909bae3ff40bf`.
The build script records executable hashes in each build.json.
Native child CPU summed over the seven inputs was MF 6.60 → 8.33 s and
ML 3.35 → 6.80 s. Peak child RSS was 57.69 → 57.71 and 27.40 → 27.30 MiB
respectively. RSS can include pre-exec process memory. Shared-host timing
and tiny counts preclude a capacity claim.

**Decision.** Keep I17 open. Obtain original master, verdict and marker
evidence for Q401. Recover the pinned KG7HF TX for Q543 and require the
authorized Brain input for the 1200S regression. Test marker provenance
separately from advisory quality and transport closure under I16, retaining
legal marker-free bytes, marked short messages and all 49 existing probe
recoveries. No new decoder, production change, validation job or breakthrough.
Advance the I18 selection and confirmation evidence review.
