# WID 0 SHORT · Correcting a delivered block without losing a good recovery

December 24, 2026. **Retain stock factor 2.** A frozen experimental check corrected one 18-bit error on a fresh two-path fade, payload and noise draw. That was the only gain across the three bounded fresh checks. Selection by simulated fade shape enriches the sample. One discordant pair in the six-case stress check gives a two-sided paired sign p of 1.0. The evidence supports a mechanism and a cheaper implementation experiment. It cannot establish a field improvement.

## What ran

Starting at [ecb4a68](trace529-results.md), the [probe](probe530.py) retains the native first-pass search. A second search adds refined closed paths at width 24 per state, then tests one- and two-bit moves from the top eight parents. The [capture](capture530.py) uses the same hashed audio for native and instrumented arms. Each extra search increments the diagnostic recovery timer. The first equality assertion caught this extra counter increment. Accounting for it explicitly left all original decisions, changes, WID, EOM, block count and bytes equal on 42 paired captures. The 14 historical guard hashes and the three 529 diagnostic hash prefixes matched. Raw observations stayed outside Git.

[The original guard](gate530.py) froze at `a54928e2a4e042fce0507561737b13c1fcfd4f8c`. Require a delivered WID 0 SHORT message and a complete 40-bit payload block changed by recovery. Fit one and two paths on preamble training chips. Choose the spacing with least aggregate held-out error from nine offsets within one sample of the measured lag. Require a benefit in every held-out quarter. For each eligible block, withhold each Walsh interval in turn and predict it using up to two neighboring intervals on either side, retaining the native sample guard. Require a unique common winner across offsets −1, 0 and +1 among the expanded top eight parents, the refined word and both recovery winners. Replay only proposed words through the native parser on the same audio. Accept only the original acquisition, WID, EOM index and block count with exactly the expected bytes. Compare against labels after deciding.

The preamble quarters share the spacing selection. The [fold-specific alternative](spacing530.py) fits common timing and spacing from each quarter's training complement. It still starts from the receiver's full-preamble delay. These comparisons use related samples.

## Fresh comparisons

E/W/M count exact, wrong and missing signal deliveries. Each null is counted separately. Acquisition and WID counts exclude nulls. Delivered bit errors use the known synthetic payload. All production settings stayed at their pinned values.

| Input group | Signals acquired / WID valid / signals | Stock E/W/M | Guard E/W/M | Delivered bit errors, stock → guard | Null deliveries |
|---|---|---|---|---|---|
| New payload and noise on 5282401 | 2 / 2 / 2 | 1/0/1 | 1/0/1 | 0 → 0 of 360 | — |
| Disjoint ordinary controls | 7 / 6 / 7 | 2/0/5 | 2/0/5 | 0 → 0 of 632 | 0/1 |
| Six disjoint envelope-selected duals | 6 / 5 / 6 | 4/1/1 | 5/0/1 | 18 → 0 of 1,592 | — |
| Second disjoint challenge and single | 7 / 7 / 7 | 4/0/3 | 4/0/3 | 0 → 0 of 1,280 | 0/1 |

Both noise inputs acquired but failed WID validation. Zero fresh exact losses, newly wrong deliveries, worsened blocks or null deliveries. Only the first envelope challenge had any eligible delivered blocks. The later stricter variants saw that improvement during development. Their own eight-case check had zero eligible blocks, so those variants still lack independent activation.

[Envelope selection](fades530.py) froze at `3018980ec9c7d74421c743d9650b0113cc3f1c20`. It compared two simulated path magnitudes per Walsh interval for 128 candidate fades with three previously observed block profiles. Only six selected channels reached the decoder. The [second screen](challenge530.py) used a separate 128-channel range, signed clock rates, relative powers and three observed profiles. It selected six duals plus separate single and null controls. Selection used channel envelopes and nominal duration only. These are diagnostic samples, with no prevalence estimate.

### Why 5301204 improved

Payload 5301204, channel 5301117, noise 5301304, audio SHA-256 prefix `27fbe7e74497231c`. On block 2 the first, refined and recovered decisions had 20, 24 and 18 errors. Quality was 0.264106, alternate boundary selected, measured lag +10. The correct word was absent from the native list and at least ten bits from the eight parents. The local two-bit search could not reach it. The expanded list placed it first. The smallest predictive lead over the next candidate was 15.883 per thousand of observed energy. Replay delivered all 184 bits exactly with the original endpoint. A native-only predictive shortlist still had ten bad bits. The expanded fit alone also selected truth, so this case establishes the importance of candidate availability. It cannot isolate an incremental benefit from the predictive veto.

On 5301202 block 6 both passes were wrong by 18 and 26 bits. Native recovery already fixed them. The check preserved all 432 bits. On exposed 5291603 block 8 even the expanded fit chose a 26-error word. Prediction selected the correct unedited parent and also retained the correct block 7.

## Exposed cases and rejected alternatives

- Among 18 exposed inputs, 13 delivered and five stayed missing. The original check corrected 5291602, 5291603, 4700182, 4700784, 4710420 and 4710436. It retained exact 4806902. It withheld harmful changes on 4701030 and 5270602. The five historical regressions, four 471 repairs and marker controls were replayed against stock. Earlier experimental routes were isolated.
- On 4710365 the simulated 0.5 ms path rounds to five samples, inside the native eight-sample exclusion. The receiver selected −27. Three of four preamble quarters opposed the local fit. Training-only short-spacing estimates were +6.75, +6.5, +6.5, +6.75. Their predictive gains per thousand were +13.538, −0.190, +4.009 and +8.416. The withheld refined word was exact. On 4710436 fold-specific spacing changed the weakest gain from +0.403 to −0.432 and dropped a 22-bit repair.
- [Neighbor timing](neighbor530.py) allowed two winning offsets if every usable adjacent block with matching first, refined and final decisions supported a winning offset under both fit and prediction. It corrected 4700202 and 4710175 but changed exact 4806902 to 17 wrong bits at the same EOM. Reject that exception.
- [Paired safeguard](paired530.py), frozen at `a716bb3a2119d9a9dfc8cab4c506608daca66555`, also requires positive prediction margins against stock at every timing. On 4806902 these were +11.060, +2.368 and −6.109 per thousand. The last veto preserved stock. The smallest margins on 4700202 and 4710175 were +43.054 and +12.106. End-to-end replay repaired 19 and 22 bits. These were exposed cases.

## Earlier corruption hidden by a missing marker

[Clock diagnosis](clock530.py) used the summed scores of blocks 2 and 4 to select timing before looking at the block 3 reference. Both neighbors had pass agreement but preferred opposite offsets. Their summed fit and predictive scores selected −1 on 5290102. Keeping 34 input bits from the expanded winner fixed and enumerating 64 tail-biting states placed truth at ranks 1, 7 and 53 across the three timings. The same timing choice kept block 3 correct on 4710427, which shares a fade. On 5291603 block 8 the fixed body excluded truth and all three state winners had at least 25 wrong bits.

[Five parser replays](marker530.py) used identical audio on 5290102. Restoring block 7 alone exposed 21 earlier errors. Replacing block 3 alone left EOM missing. Restoring block 7 with the expanded fit winner left four errors, and with the center-timing state winner left one. The adjacent-timing winner plus marker restoration returned all 288 bits exactly. Only this one capture met the diagnostic pattern. Keep marker restoration withheld.

## Cost and next experiment

[Audit](audit530.py) and [parent ablation](parent530.py) evaluated 16 eligible blocks from the 42 captures. Median cached Python scoring took 86.91 ms of CPU for the full shortlist and 23.58 ms for the set of up to four words comprising stock, refined, expanded fit winner and best expanded pre-edit parent. The original preamble fit took about 38 ms median across eligible block records, computed once per burst. Audit peak process RSS was 114,464 KiB. Timings exclude acquisition, trellis expansion, parser replay and I/O. They measure separate diagnostic runs on cached data.

Among the 12 blocks admitted by the original preamble test, using only stock, refined and the best unedited expanded parent selected the correct word on all 12. Keeping the expanded fit winner as a fourth option also worked. Removing the parent instead lost the 5291603 block 8 repair. On rejected single 5270602 the three-word parent choice would increase errors from 8 to 28. This subset was chosen after seeing ranks. It needs independent verification.

Test the smaller candidate set in parent530.py against gate530.py. Implement a scratch-only native probe that keeps the original recovery and reuses its first-pass ranking. Add the refined paths, retain the highest-scoring parent before local bit flips, and compare that parent, the refined word and the stock recovery at all three timings. Compare adding the expanded search winner as a fourth option. Keep the original four-quarter preamble guard and the fold-specific alternative separate. Require complete payload blocks, exact parser replay and preserved neighboring bytes. Check all 16 exposed eligible blocks, especially 5301204 block 2, 5291603 blocks 7 and 8, 4806902, 4710436 and 5270602. Verify the small set against independent Python scores and measure incremental CPU and peak RSS without trace I/O. Freeze before a small disjoint, channel-only screened challenge with single and noise controls. Require an independently activated exact gain without new wrongs, exact losses, worsened blocks or null acceptance. Treat marker530.py as diagnostic only. Test its timing assumption on other earlier disagreements before considering any marker restoration. Keep large comparisons for Sindri.

## Evidence from Sindri

Rechecked December 24, 2026. [PR #37](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/37) merged at 54bc5aa50022c6ae585dfbeae5081875f9fc6aae. The [controller](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/37#issuecomment-8020588955) reports 709/709 each, ARM64 `1797937986617265974-5b62a1cffd6c` and x86 `1797937986260701216-dab1de69df6b`. It reports 59 of 144 shared decodes different with 32 outcome changes. ARM/x86 CPU totals were 18.30/7.15 h and peak task memory 27.4/22.6 MiB. [#34](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/34) remains at 25/25 per target.

I summed the 240 published [#39 cells](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/39#issuecomment-8020589229) using the [frozen definitions](https://github.com/Alex-Pennington/mARScom-modem/blob/5aecb54b4ee1d018245d029f54ecff6ba612c144/tests/wid0_integrity/POOL_ENDPOINT.md). Excluding smoke, bridge and x86 pilot gives 10,368 ARM and 10,352 x86 primary pairs, 62/46 gains, 1/0 exact losses, the same 1/0 new wrongs and 0/192 noise deliveries. Reject L. Task exports and receipts remain on the controller. Verify digests, [pool_gate.py](pool_gate.py), [payload_audit.py](payload_audit.py), the 18 carried tasks, ARM batch-0399 retry, batch-0431 row 6 and bridge fields when private evidence becomes available.

## Reproduction

Use research branch scripts through [1073c37](https://github.com/Alex-Pennington/mARScom-modem/commit/1073c379118add5faaf2f11f688992858835d235), starting from [529](trace529-results.md). Use the absolute modem repository path at source `cfe6fb9130ac96556e3358390fef26f396f9be6f` as MODEM_SOURCE. Set PYTHONPATH to the research checkout's tests/wid0_integrity directory. Use fresh private working storage outside Git. [Preparation](prepare530.py) reconstructs test sources without running older panels after scratch cleanup. [Capture](capture530.py) resumes verified ready directories. Retain complete captures for follow-up. Resolve a partial directory before retrying it.

Linux x86_64 AMD EPYC 9V74, GCC 14.2.0 C++17 -O2 -static -ffp-contract=off -pthread, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0. Synthetic SHORT, 9,600 samples/s, −3 dB referenced to 3 kHz for fresh signals. Gaussian two-sigma Doppler 0.5 Hz, 0.5/1/2 ms and −6/0/+6 dB relative path power, 300–2700, 300–2350 or 450–2550 Hz audio and ±75 Hz with ±20 ppm. Fresh draws are real-first. Size and payload use stream 13, noise 1, fades 100/101. Exact seed, sign, gain and filter pairings are in each generator. Historical controls retain their original settings. No station equipment or production changes.

```bash
umask 077
export OPENBLAS_NUM_THREADS=1
python3 "$PYTHONPATH/prepare530.py" "$MODEM_SOURCE"
python3 "$PYTHONPATH/probe530.py"
python3 "$PYTHONPATH/capture530.py"
python3 "$PYTHONPATH/gate530.py" check
python3 "$PYTHONPATH/gate530.py" fresh
python3 -c 'import bypass529 as b; b.build(); b.bank(5290102)'
python3 "$PYTHONPATH/clock530.py"
python3 "$PYTHONPATH/fades530.py" run
python3 "$PYTHONPATH/spacing530.py"
python3 "$PYTHONPATH/neighbor530.py"
python3 "$PYTHONPATH/paired530.py" check
python3 "$PYTHONPATH/paired530.py" fresh
python3 "$PYTHONPATH/marker530.py"
python3 "$PYTHONPATH/audit530.py"
python3 "$PYTHONPATH/parent530.py"
```
