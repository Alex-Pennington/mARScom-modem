# WID 0 SHORT independent validation · December 22, 2026

**Reject promotion.** The held-out gain check P produced a measurable exact-delivery improvement and failed the predeclared integrity criterion. Keep stock factor 2. No production, QTH or defaults change.

## Paired outcomes

One unique seed per pair. The primary endpoint is exact delivery on the 864 weak two-path cases only. Each decoder must report SHORT WID 0, the right EOM bit and identical payload. Other EOM reports are wrong. A missing EOM is missing. P retains the refined word when a proposed override fails to improve prediction of symbols omitted from gain fitting. It does not suppress delivery.

| Scenario | N | Stock exact / wrong / missing | P exact / wrong / missing | Exact gains / losses | New wrong |
|---|---:|---|---|---|---:|
|Two paths −3 dB|864|447 / 69 / 348|453 / 66 / 345|6 / 0|1|
|Two paths +8 dB|108|107 / 0 / 1|107 / 0 / 1|0 / 0|0|
|One fading path −3 dB|96|49 / 9 / 38|49 / 9 / 38|0 / 0|0|
|Filtered noise|48|0 / 0 / 48|0 / 0 / 48|0 / 0|0|

Primary exact delivery rose from 51.74% to 52.43%, a gain of 0.69 percentage points. Two-sided exact paired sign test p = 0.03125. Descriptive 95% percentile interval +0.23 to +1.27 points from 10,000 within-cell seed resamples. Only six discordant exact outcomes. The interval cannot capture unseen regressions in cells with no discordance. Individual cell effects are exploratory.

Four wrong and two missing messages became exact. One missing became wrong. This explains the net reduction of three wrong deliveries. Neither control signal class changed delivery categories. All noise cases raised the preliminary acquisition flag, none identified SHORT WID 0. Valid identifications were 760/864, 108/108 and 86/96 on the signal panels. No recovery calls occurred at +8 dB, so that panel does not establish high-SNR efficacy.

## Failure analysis

4700083, +75 Hz/+20 ppm, 0.5 ms, delayed tap +6 dB, 300–2700 Hz. Both receivers decoded 22 erroneous payload bits in block 4. Recovery there changed 18 errors to 22 with a positive predictive advantage of 0.00222049. In block 8 the check correctly rejected a proposed change from 0 to 20 errors (advantage −0.01079495). This restored the true EOM at bit 296 and exposed the earlier corruption. Stock returned no EOM. An accurate end marker cannot certify the payload.

| Seed | Stock → P | Injected separation in samples | Estimated signed delay | Changed block |
|---|---|---:|---:|---:|
|4700042|Missing → exact|5|26|11|
|4700083|Missing → wrong|5|21|8|
|4700162|Missing → exact|10|−27|3|
|4700180|Wrong → exact|10|28|0|
|4700279|Wrong → exact|19|19|4|
|4700393|Wrong → exact|10|20|1|
|4700836|Wrong → exact|19|−18|1|

Four of six gains occurred with absolute delay more than one sample away from the modeled spacing. Hypothesis only, P may mitigate false path admission. The changed subset alone cannot estimate this effect. Next compare the full set of accepted and rejected overrides by delay error and earlier-block evidence. Model the risk of restoring EOM after a questionable earlier block. Do not assume all multiple-override messages should be discarded. Reserve fresh independent seeds.

## Local computational cost

Same audio, two full receiver calls, order balanced within each cell and offset sign. Timing excludes synthesis. Seven concurrent processes on Linux x86_64 AMD EPYC 9V74, Python 3.12.16, glibc 2.41, g++ 14.2.0, C++17 -O2 -pthread. Thread CPU and monotonic elapsed durations include instrumentation. Peak RSS is a shared process high-water mark across both decodes and synthesis, 13,696 KiB. It cannot establish incremental memory cost.

| All 1,116 pairs | Stock | P |
|---|---:|---:|
|Thread CPU total, s|1065.704|1069.342|
|CPU median / p95, ms|917.23 / 1519.20|933.50 / 1529.43|
|Elapsed median / p95, ms|919.98 / 1535.59|936.14 / 1544.05|
|Recovery CPU total, s|59.592|58.982|
|Exact payload bits per receiver CPU second|153.69|154.91|

Whole-receiver CPU +0.341% (stock first +0.264%, P first +0.419%). Paired percentile interval −0.39% to +1.06% from 5,000 resamples stratified by condition and run order. No clear overall timing change. Of 139 recovery calls, 72 proposed a change. Evaluating P took 15.745 ms total CPU, averaging 218.7 µs per proposed change including template reconstruction. P blocked 46 changes across 43 messages. Aggregate timing differences include host variability. Local cost does not predict ARM performance.

## Cells

Primary cells have 32 seeds each. Relative power is delayed minus direct. Final column counts rejected block overrides.

| Filter Hz | Delay ms | dB | Stock E/W/M | P E/W/M | Gains | Losses | New wrong | Blocked |
|---|---:|---:|---|---|---:|---:|---:|---:|
|300–2700 | 0.5 | -6 | 14/4/14 | 14/4/14 | 0 | 0 | 0 | 0|
|300–2700 | 0.5 | 0 | 22/2/8 | 23/2/7 | 1 | 0 | 0 | 1|
|300–2700 | 0.5 | 6 | 15/4/13 | 15/5/12 | 0 | 0 | 1 | 1|
|300–2700 | 1 | -6 | 17/1/14 | 17/1/14 | 0 | 0 | 0 | 2|
|300–2700 | 1 | 0 | 19/3/10 | 19/3/10 | 0 | 0 | 0 | 2|
|300–2700 | 1 | 6 | 17/3/12 | 19/2/11 | 2 | 0 | 0 | 3|
|300–2700 | 2 | -6 | 17/1/14 | 17/1/14 | 0 | 0 | 0 | 1|
|300–2700 | 2 | 0 | 20/4/8 | 20/4/8 | 0 | 0 | 0 | 2|
|300–2700 | 2 | 6 | 15/3/14 | 16/2/14 | 1 | 0 | 0 | 4|
|450–2550 | 0.5 | -6 | 18/1/13 | 18/1/13 | 0 | 0 | 0 | 0|
|450–2550 | 0.5 | 0 | 13/2/17 | 13/2/17 | 0 | 0 | 0 | 1|
|450–2550 | 0.5 | 6 | 19/4/9 | 19/4/9 | 0 | 0 | 0 | 0|
|450–2550 | 1 | -6 | 11/4/17 | 12/3/17 | 1 | 0 | 0 | 3|
|450–2550 | 1 | 0 | 18/1/13 | 18/1/13 | 0 | 0 | 0 | 0|
|450–2550 | 1 | 6 | 19/2/11 | 19/2/11 | 0 | 0 | 0 | 1|
|450–2550 | 2 | -6 | 17/0/15 | 17/0/15 | 0 | 0 | 0 | 0|
|450–2550 | 2 | 0 | 14/1/17 | 14/1/17 | 0 | 0 | 0 | 3|
|450–2550 | 2 | 6 | 11/3/18 | 11/3/18 | 0 | 0 | 0 | 3|
|300–2350 | 0.5 | -6 | 17/2/13 | 17/2/13 | 0 | 0 | 0 | 0|
|300–2350 | 0.5 | 0 | 11/3/18 | 11/3/18 | 0 | 0 | 0 | 2|
|300–2350 | 0.5 | 6 | 19/3/10 | 19/3/10 | 0 | 0 | 0 | 0|
|300–2350 | 1 | -6 | 15/2/15 | 15/2/15 | 0 | 0 | 0 | 1|
|300–2350 | 1 | 0 | 20/3/9 | 20/3/9 | 0 | 0 | 0 | 3|
|300–2350 | 1 | 6 | 21/1/10 | 21/1/10 | 0 | 0 | 0 | 1|
|300–2350 | 2 | -6 | 13/6/13 | 13/6/13 | 0 | 0 | 0 | 3|
|300–2350 | 2 | 0 | 17/3/12 | 17/3/12 | 0 | 0 | 0 | 3|
|300–2350 | 2 | 6 | 18/3/11 | 19/2/11 | 1 | 0 | 0 | 1|

Controls grouped by filter. Dual +8 dB uses four per delay and power combination.

| Filter Hz | Model | SNR or noise reference dB | Stock E/W/M | P E/W/M | Gains | Losses | New wrong | Blocked |
|---|---|---:|---|---|---:|---:|---:|---:|
|300–2700 | dual | 8 | 36/0/0 | 36/0/0 | 0 | 0 | 0 | 0|
|450–2550 | dual | 8 | 35/0/1 | 35/0/1 | 0 | 0 | 0 | 0|
|300–2350 | dual | 8 | 36/0/0 | 36/0/0 | 0 | 0 | 0 | 0|
|300–2700 | single | -3 | 17/4/11 | 17/4/11 | 0 | 0 | 0 | 4|
|450–2550 | single | -3 | 17/5/10 | 17/5/10 | 0 | 0 | 0 | 1|
|300–2350 | single | -3 | 15/0/17 | 15/0/17 | 0 | 0 | 0 | 0|
|300–2700 | null | -3 | 0/0/16 | 0/0/16 | 0 | 0 | 0 | 0|
|450–2550 | null | -3 | 0/0/16 | 0/0/16 | 0 | 0 | 0 | 0|
|300–2350 | null | -3 | 0/0/16 | 0/0/16 | 0 | 0 | 0 | 0|

## Reproduction

Plan b1c8603, scripts at db79459842c07c457fa9a6cbd816851b031ef6f3 in tests/wid0_integrity, source dca8e9586885960c457e2ebf9ec98e56e0521f5b. From an empty build directory set scripts and source_root to their absolute paths and run

```sh
python "$scripts/generate.py" "$source_root"
python "$scripts/predictive_panel.py"
python "$scripts/predictive_verify.py"
python "$scripts/predictive_failures.py"
python "$scripts/predictive_report.py"
```

Seeds 4700001–4701116, 9600 Hz, 0.5 Hz fading, ±75 Hz and corresponding ±20 ppm, 8th-order filters per edge. Normalized total path power. Noise controls use matched noise without signal. External labels only. All 27 primary cell spot checks matched native metadata and bytes. All seven class changes reproduced in reverse execution order and diagnostic replays. No raw logs in Git.

Timing-independent outcome SHA256 c8880b91ba8bf5e14990adca17758e7c693e85b9cd93d05fce093282872faf04. Local predictive.jsonl including variable timings SHA256 25d3abc9c0ae68b3662afe676fa0ec06e45f09b7a07f2b23eecb8dd8b7100487.
