# WID 0 SHORT recovery overrides · December 22, 2026

## What the checks measure

An override replaces the refined 40-bit word. Margin is the stock winning normalized explained energy minus that of the refined word, each optimized over the normal timing offsets. It is not the gap to the runner-up. For predictive evidence, hold timing at the tracked center. For each candidate and nominal 32-chip Walsh symbol, estimate two complex gains by least squares on up to two neighboring symbol intervals each side. Exclude the test interval and a guard of floor((8 × samples per chip + absolute delay + timing radius) / stride) subsampled points each side. Evaluate the omitted interval and sum residual energy over available intervals. Predictive advantage is original minus winner residual divided by received energy. Positive favors the override.

Only gain fitting excludes the test symbol. Both candidate generation and initial selection saw the block. This is a receiver consistency check, not an independent evaluation sample. Independent seeds test complete delivery. Eligibility, candidate lists, search scores, timing and EOM logic remain unchanged. Triple agreement means first traceback, closed first-pass path and refined word coincide.

## Diagnostic evidence

On 128 earlier two-path −3 dB cases (4610001–64, both offset signs), 22 bursts reached 26 recovery calls. 22 kept the same word, one repaired a word and three changed wrong words to other wrong words. Two previously identified losses and ten previously exact recovery bursts selected from the 464/465 panels are separate diagnostic samples. Of those ten, two corrected errors and eight kept the word. Diagnostic stock output matched the native executable.

| Seed and offset sign | Block | Errors before → after | Margin | Predictive advantage |
|---|---:|---|---:|---:|
|4660100− at +8 dB|2|0 → 7|0.004610|+0.008299|
|4620028−|9|0 → 25|0.013731|−0.013986|
|4610059−|6|14 → 0|0.063205|+0.070137|
|4640003−|8|22 → 0|0.029221|+0.039221|
|4640026−|0|22 → 0|0.063699|+0.051339|

Both harmful examples had triple agreement. The predictive rule alone would still permit the first. A small margin alone misses the second. The two checks together protected both selected messages. These cases motivated the thresholds and do not count as validation.

## Frozen fresh tests

Stock compared with four ways to retain the refined word instead of overriding it. M requires margin ≥0.01 to override. P requires positive predictive advantage. C requires both. T applies C only under triple agreement. These checks return a word, never a message veto. Two distinct seeds must gain exact deliveries without any exact losses, new wrong deliveries or noise acceptance. Replication required.

Each panel contains 96 new seeds. SHORT, synthetic 9600 Hz, 300–2700 Hz filtered, 0.5 Hz fading, signs of 75 Hz and 20 ppm paired together. Both signs at −3 dB on equal nominal paths spaced 1 ms, first 32 also at +8. First 24 at −3 with one path and first 16 once with matched filtered noise alone. Count independent seeds, not signs or conditions. Exact requires matching SHORT identification, payload and end position.

### Discovery · 4680001–4680096

| Exact / wrong / missing | Stock | M | P | C | T |
|---|---|---|---|---|---|
|Two paths −3|101/12/79|102/12/78|102/12/78|102/12/78|101/12/79|
|Two paths +8|64/0/0|64/0/0|64/0/0|64/0/0|64/0/0|
|One path −3|21/7/20|21/7/20|22/6/20|22/6/20|21/7/20|
|Noise alone|0/0/16|0/0/16|0/0/16|0/0/16|0/0/16|

50 bursts reached 58 recovery calls. Of 16 actual overrides, one fixed a word, three broke correct words and 12 left incorrect words incorrect. P and C blocked all three harmful changes while retaining the correction. The two exact gains came from different seeds and channel models.

| Seed | Block | Stock error change | Margin | Predictive advantage | Effect of P |
|---|---:|---|---:|---:|---|
|4680014−|8|0 → 21|0.008879|−0.040396|Missing → exact at bit 296|
|4680022+ single|4|0 → 19|0.017351|−0.030418|Wrong → exact, false delay −29|
|4680048+|9|20 → 0|0.014941|+0.018609|Kept correction|
|4680055−|4|0 → 20|0.001629|−0.011510|Block fixed, EOM still missing|

P can block partial improvements. On 4680015− stock reduced errors from 27 to 9 while P kept 27. Neither choice recovered the message. An improved delivery count does not imply fewer bit errors on every failed message.

### Independent confirmation · 4690001–4690096

Frozen in 14f60415. P was primary. No thresholds changed.

| Exact / wrong / missing | Stock | M | P | C | T |
|---|---|---|---|---|---|
|Two paths −3|110/20/62|111/20/61|111/20/61|111/20/61|110/20/62|
|Two paths +8|64/0/0|64/0/0|64/0/0|64/0/0|64/0/0|
|One path −3|18/4/26|19/4/25|19/4/25|19/4/25|18/4/26|
|Noise alone|0/0/16|0/0/16|0/0/16|0/0/16|0/0/16|

51 bursts reached 60 calls and 29 overrides. Five fixed a word, five corrupted a correct word and 19 replaced one incorrect word with another. P retained all five full corrections and prevented all five corruptions. Two missing deliveries became exact on 4690035− dual block 2 and 4690002− single block 12. Three other repairs left wrong messages. The single-path gain had a spurious +29 sample delay. Both single-path gains across panels had absolute delay 29. Test passband and delay sensitivity before inferring a general effect.

## Decision

P and C met the local screen twice. Prefer P for further tests because the margin gate added no complete-message gain over P. M gained three messages across both panels and T gained none. Among 608 signal cases, stock had 378 exact, 43 wrong and 187 missing. P had 382 exact, 42 wrong and 184 missing. Four unique seed wins and zero losses, no new wrongs, no deliveries on 32 null cases. Both +8 panels were ceiling controls with no recovery calls. No evidence of high-SNR efficacy. Across 45 overrides P blocked 29 including eight destructive overrides, eight partial improvements, eleven changes increasing errors on already incorrect blocks and two ties. It allowed six complete block repairs, seven partial improvements and three changes increasing errors on already incorrect blocks. This does not resolve all wrong payloads.

Only two discordant seed wins in the independent panel. Even combining both panels gives a descriptive two-sided exact sign probability of 0.125 under equal win/loss chances, before considering rule selection. No promotion. Keep stock factor 2. Next freeze a larger independent test of P against stock across delay, relative power and passband variation, include controls, quantify runtime only for changed candidates and check separate implementations. No QTH resubmission.

## Reproduce

Local Python 3.12.16, g++ 14.2.0. Use scripts at 14f60415 on sindri/dsp-research under tests/wid0_integrity. Run generate.py against dca8e9586885960c457e2ebf9ec98e56e0521f5b in an empty build directory. Put the scripts directory on PYTHONPATH. Run override_trace.py, then override_screen.py and python -c 'import override_screen as o; o.panel(4690000)'. For each ov file run override_audit.py with its filename. To reconstruct the ten selected development traces, use override_trace.trace(t) on prior delay.jsonl and admit4650000.jsonl rows [t, mode, arms] where mode is dual and stock has exact status, nonzero lag and a delay request.

Arms follow stock, M, P, C, T. Reuse stock until an override can differ. Replay affected arms and check all in reverse order on flagged bursts. Independently rerun all arms for each actual override. All 101 bursts reaching recovery were audited with external transmitted-word labels, checking native stock end and bytes on dual cases. Labels include EOM and zero padding. Raw files stay outside Git. This is simulation on one host, separate from issue #34.

SHA256
- overrides.jsonl e53db5db84f8d05411134a35730174475d021e7ce3c86fc18735c77d802e256f
- ov4680000.jsonl e4acb85ecb40b8e12817f238723fe368ff8bfd6d000860e0621c50881c6e0671
- First audit 4eb5b0004e1d00cf6d2fe5e9ae8c8be2f74c59512498d6e54276ab007995af72
- ov4690000.jsonl 1727c678745237c05e3bd0008361430f9bf8811caf1754246df82126e1bbb570
- Second audit ceb66655580ae0731f4cc63bb6af41c5956634d7d7dc00b05bc3bb1dd26fa5a5
