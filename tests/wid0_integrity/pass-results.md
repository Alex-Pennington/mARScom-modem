# WID 0 SHORT · agreement before recovery, December 22, 2026

The first Viterbi word trains the refined closed-path pass. The decisions are dependent. Agreement on routine words can give a misleading picture of reliability in the specific cases selected for recovery.

## Archived proposals

Compared the two words before recovery on P's trajectory and cross-checked all 122 block labels and decisions against the timing study. All counts refer to 40-bit synthetic words including any marker and padding. The proposed word differs from the refined word by construction.

| Archive | Agreed, correct | Agreed, wrong | Differed, refined correct | Differed, refined wrong |
|---|---:|---:|---:|---:|
| 470 | 1 | 1 | 10 | 60 |
| 471 | 1 | 0 | 5 | 44 |

Only two of 17 clean words were identified by agreement. In all five prior partial-repair regressions the two passes disagreed by 18, 18, 14, 20 and 22 bits in ascending seed order. Both were wrong in every case. A simple agreement veto cannot separate those partial repairs. It also suppresses a full repair on 4700695. Reject that veto.

## Fresh paired diagnostic

The 473 panel used 12 matched seed groups, stock and P on identical audio. A traced in-range word can contribute even when the full message is missing. Results are conditional on reaching the block. Repeated words within a seed are dependent.

| Scenario | Correct among agreements | Refined correct among disagreements | Exact / wrong / missing per arm |
|---|---:|---:|---:|
| Two paths −3 dB | 74/74 | 6/9 | 6 / 1 / 5 |
| Two paths +8 dB | 105/105 | — | 12 / 0 / 0 |
| Single path −3 dB | 59/59 | 6/7 | 5 / 0 / 7 |
| Noise | — | — | 0 / 0 / 12 |

None of the 238 agreements was a changed-word proposal. The only proposal repaired block 5 of 4730005 from 19 errors to zero, after 13 and five errors remained in blocks 3 and 4. Both arms delivered a wrong message. This is another reason to inspect the entire payload.

## Marker-only exception

Freeze at 43d833e09f4521df8ca16b2853c8178e79203522. Compare stock with skipping recovery only when both words agree and appending the word to the decoded sequence completes a detected EOM. No reference input enters the receiver. This changes stock recovery in an isolated build only. It cannot guarantee earlier payload integrity.

| Selected seed | Earlier observation | Stock → marker rule |
|---|---|---|
| 4700096 | Agreement correct, overwrite added nine errors | Missing → exact at bit 224 |
| 4700695 | Agreement wrong, overwrite repaired 18 errors | Missing → missing, repair preserved |
| 4710427 | Agreement correct, overwrite added 22 errors | Missing → exact at bit 288 |
| 4700083 | Prior P restoration exposed earlier corruption | Missing → missing |

These are development cases. The separate 474 screen selected eight new seeds solely by payload length modulo 40 (0 or 8 bits), enriching for intact markers in a single final block. Each had a weak dual, strong dual, weak single and noise condition paired across receivers. Require two fresh exact gains on distinct seeds and no exact loss, new wrong, null acceptance or lost correct word.

Zero protected markers occurred. Two agreements at eligible calls on 4740021 did not complete a marker. Stock and candidate matched in metadata and bytes across all 32 cases. Exact / wrong / missing were 3/1/4 on weak dual, 8/0/0 on strong dual, 4/2/2 on single and 0/0/8 on noise. No gains, losses, new wrongs or noise accepts. No fresh efficacy or safety evidence at the intervention point. Keep stock factor 2. Do not enlarge this local panel. Next examine why blocks 3 and 4 on 4730005 escaped correction while block 5 was repaired, separating admission, candidate availability and ranking. Preserve existing Sindri study and assess its endpoint changes separately.

## Reproduction

Use scripts through 43d833e09f4521df8ca16b2853c8178e79203522 in tests/wid0_integrity and the original private predictive and eom-trace builds from [the EOM study](eom-results.md), with the archived predictive.jsonl and eom471.jsonl. Use a fresh scratch copy, Python 3.12.16 with assertions enabled, Linux x86_64 g++ 14.2.0 -O2 C++17. Set scripts and PYTHONPATH to the script directory. All new cases use 9600 Hz, nominal 3 kHz SNR, 300–2700 Hz filtering, 0.5 Hz fading and signed ±75 Hz with matching ±20 ppm. See the two control scripts for exact seed and tap mapping. No pool jobs or raw logs committed.

```sh
python3 "$scripts/pass_probe.py" 470 > pass470.jsonl
python3 "$scripts/pass_probe.py" 471 > pass471.jsonl
python3 "$scripts/pass_replay.py"
python3 "$scripts/pass_control.py"
python3 "$scripts/pass_marker.py"
sha256sum pass470.jsonl pass471.jsonl pass473.jsonl pass474.jsonl
```

Private output SHA-256 in that order

- 945a8478730664ddaa1344bf079656135675da95e3be4e6c5061bf5ecacdafc0
- 67898c524ca541f977116ecf46e847cdfdf0e51855ee4a1ed89be0ac77e29957
- 6b8d6643d653c14b41625790e52d071a847947251aa76995608007572bb46ac9
- c5a9346a9b7026883498ddb92999ec7b7c9bf3def055f0719a9f8aa8d6263532
