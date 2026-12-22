# WID 0 SHORT secondary-delay test · December 22, 2026

Reject both fallbacks. Keep factor 2 and production admission unchanged. All evidence here is local simulation.

## Why recovery was skipped

The maintained receiver averages fixed-section correlations over three accepted preamble frames. A strict local peak needs at least eight samples of separation and more than 45% of the tracked peak. The first and last rows already descend at +8. The middle row barely separates +10 from +11 (0.35709). The measured maxima need not equal physical tap separation.

| Seed / block | Peak samples | Relative strength | Target bit errors, stock → either fallback | Other remaining errors |
|---|---:|---:|---:|---|
|4610008 / 0|+7|0.62400|22 → 15|19 in block 1|
|4610030 / 1|+10|0.35711|26 → 19|None|
|4610044 / 1|+7|0.47164|13 → 0|20 in block 6|

Baseline matched native payloads and end positions. In diagnostic replays, forcing +10, −10, +9 or −9 samples never recovered a complete message. Other corrupt blocks failed the alternate boundary test. Delay alone cannot explain all the errors.

## Frozen screen

Only after a stock miss, arm 1 admits strict peaks at absolute lag ≥7 and ratio >0.30. Arm 2 also requires mean coherent strength ≥0.14 and ≥0.12 in two or more frames. Each frame weights the magnitude correlation by the magnitude of the summed section phasors divided by the sum of their magnitudes. Neither arm uses injected delay or truth. Advance only on exact gains across at least two distinct seeds, no exact losses, new wrong deliveries, extra control detections, null accepts or high-SNR regressions.

32 matched seeds 4640001–4640032, both signs of 75 Hz and 20 ppm together, 9600 Hz, 300–2700 Hz, 0.5 Hz fading. Dual uses equal nominal paths 1 ms apart. Single retains the first fading path. Null uses only the matched filtered noise once per seed. Signs and conditions share seeds. Counts are paired observations, not 224 independent seeds.

| Condition | Stock exact/wrong/missing | Relaxed | Coherent | Nonzero estimates in arm order | Bursts using recovery |
|---|---|---|---|---|---|
|Dual −3 dB|36/2/26|36/2/26|36/2/26|39/53/50|7/12/11|
|Single −3 dB|22/9/33|18/13/33|22/9/33|10/46/15|4/15/4|
|Noise only|0/0/32|0/0/32|0/0/32|0/0/0|0/0/0|
|Dual +8 dB|62/2/0|62/2/0|62/2/0|49/58/58|0/0/0|

We evaluated estimates eagerly even when recovery did not request a delay. Actual use requires a request and a nonzero estimate. All 32 noise cases set the preliminary acquisition flag, none identified SHORT WID 0 or decoded a block. This tests end-to-end false acceptance and gives no conditional evidence about the delay detector on noise after a valid header. No veto introduced.

Absolute lags 9–11 occurred 39/47/48 times at −3 and 49/57/56 at +8 on dual paths. This proximity measure ignores direction. No dual outcome changed. On 4640013 negative, −10 reduced errors from 23 to 11. On 4640006 negative, stock already used −9 and retained 17 errors. The relaxed rule corrupted exact single-path deliveries on 4640008−, 4640017+, 4640019+ and 4640027−. Five additional coherent single-path estimates remained unused. Reversing arm order reproduced all recorded fields for these four losses and all four dual wrong deliveries. All eight ended at the expected bit.

Next isolate admission on +8 dB cases 4640014− (21 errors, no delay) and 4640021+ (15 errors, −10). Neither requested recovery. Check quality, boundary comparison and whether the true word enters a diagnostic search. Keep truth out of receiver decisions.

## Reproduction

Use the scripts at ff42d40ef3b9090cf5314d40e5c4f2676bfe7c2b in tests/wid0_integrity with source at dca8e9586885960c457e2ebf9ec98e56e0521f5b. From an empty build directory run Python 3.12.16 on generate.py with the pinned source root, then delay_trace.py and delay_validation.py without arguments. Use g++ 14.2.0. Keep raw logs outside Git. Each JSONL row stores input, mode and stock/relaxed/coherent tuples of status, lag, callback count, acquisition flag and overlapping bit errors. Use whole payload and EOM for exactness. Expected delay.jsonl SHA256 is 9ae27164259d8c0bad0135e2437641b6eb28b8775ac57ff4c6601b0dd2db59c8.
