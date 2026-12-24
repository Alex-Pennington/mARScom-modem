# WID 0 SHORT · Protecting the payload before restoring EOM

December 24, 2026. **Keep factor 2.** No candidate earned an independent exact gain. Restoring a lost marker alone would have released two bad payloads. The strongest fresh repair corrected 28 wrong bits with new payload and noise on a previously used fade. All results below the pool section are offline diagnostics.

## Sindri evidence boundary

The [controller report](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/37#issuecomment-8020588955) lists 709/709 accepted on ARM64 under `1797937986617265974-5b62a1cffd6c` and on x86_64 under `1797937986260701216-dab1de69df6b`. ARM batch-0399 took two attempts. x86 carried 18 tasks. CPU was 18.30 / 7.15 hours and peak RSS 27.4 / 22.6 MiB respectively. Of 144 shared checks, 59 differed in decode and 32 in outcome.

Independent arithmetic on the [240 published cells](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/39#issuecomment-8020589229) against the [frozen design](https://github.com/Alex-Pennington/mARScom-modem/blob/5aecb54b4ee1d018245d029f54ecff6ba612c144/tests/wid0_integrity/POOL_ENDPOINT.md) gives 20,720 primary pairs excluding smoke, bridge and x86 pilot. ARM64 had 62 exact gains and one loss to a new wrong in 10,368. x86 had 46 gains and no losses in 10,352. Separate noise controls yielded 0/192 deliveries. Keep L rejected. [#34](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/34) has no new evidence. Task receipts and private exports remain unavailable here. Verify export digests, run [pool_gate.py](pool_gate.py) and [payload_audit.py](payload_audit.py), and trace ARM batch-0431 row 6, the retry, carried tasks and first divergent bridge fields on receipt. No new submission.

## The first disagreement

[Trace](trace529.py) records first-pass, refined and recovered output in payload order. [Map](map529.py) checks emitted bits and the 32-bit marker, maps coverage and computes waveform scores before comparing with the reference. Blocks are zero-based. Weighted outputs use pooled, early and late noise estimates from one audio record. They are correlated.

| Seed | Stock and recovery | Weighted outputs in order | Effect of the two vetoes |
|---|---|---|---|
| 4700096 | Both passes exact through EOM 224. Recovery changed marker bits 16, 18 and 21 in block 6 | 12, 18, 12 bad bits in block 2 | Neither admits |
| 4710427 | Both passes exact through EOM 288. Recovery in block 7 changed three of eight payload bits and 19 marker bits | Exact, exact, stopped 168 bits early | Complete-block agreement admits |
| 5282803 | First pass had the marker. Refinement damaged 13 marker bits and left 18 and 16 bad payload bits in blocks 4 and 5 | 20, 30, 20 bad bits in blocks 1–2 | Neither admits |
| 5282205 | Stock covered 40 of 360 bits | Three exact deliveries | Full agreement among filters admits |

Requiring both vetoes rejects every case. On 5282803 the measured lag was zero. Pooled minus stock scores on the stock grid, scaled by 1,000, are below. Positive favors pooled. Fit takes the best 20 ms segment-based score across clocks. Prediction holds out one Walsh interval at a time at center timing, estimating gains from up to two neighbors per side with the native guard.

| Block | Fit | Prediction | Correct source |
|---|---:|---:|---|
| 1 | −25.693 | −19.504 | Stock |
| 2 | +6.128 | −6.365 | Stock |
| 4 | +2.393 | +16.401 | Pooled |
| 5 | −1.711 | −6.841 | Pooled |

Prediction failed on block 5 on all four grids. Fixing the marker suffix to the same bits still gave −9.212 on the stock grid. No label-based splice.

## Four frozen diagnostic checks

Each row uses its own paired stock inputs. E/W/M mean exact, wrong and missing, including a silent null under missing. Conditional rows have new payloads on earlier fades. Independent rows have new channel, noise and payload draws with single and dual controls and one null per rule. Do not pool these rows as one estimate. No fresh exact loss, new wrong or null acceptance occurred.

| Rule and pre-test commit | Conditional / independent | Stock E/W/M → tested E/W/M | Independent E/W/M in both arms |
|---|---:|---|---|
| [Marker rollback](rollback529.py) df288ed | 6 / 6 | 5/1/6 → 5/1/6 | 3/0/3 |
| [Full suffix agreement](suffix529.py) 0f8daa5 | 4 / 5 | 6/1/2 → 7/1/1 | 4/0/1 |
| [Delivered block](verify529.py) 3223846 | 6 / 5 | 5/1/5 → 6/0/5 | 2/0/3 |
| [Local agreement plus suffix replay](local529.py) eb5ebd6 | 4 / 4 | 3/2/3 → 4/2/2 | 2/0/2 |

**Marker rollback.** Require a missing delivery, the first refined EOM byte-aligned, both passes equal on all words through it, exactly one recovered change in a marker block and native replay matching the proposed endpoint and bytes. This restored 4700096 and 4710427. All 14 historical control hash prefixes matched. Only those two changed, leaving 4806902 exact and the five regressions, four 471 controls and other marker controls unchanged. This checks isolation from stock. It does not validate the earlier experimental fixes. 5282803 and 5282205 stayed missing. On fresh 5290101 and 5290102 both passes contained the intact marker before recovery. Earlier pass disagreements prevented releasing 27 errors in block 2 and 21 in block 3 respectively. Reject a marker-only rollback.

**Uncovered suffix.** On 5282205 stock stopped at block 1 on weak quality 0.23729 and pass disagreement. At measured lag −9 the proposed word beat the first and refined rivals in fit and prediction by (+49.987, +59.375) and (+46.605, +42.719) per thousand. Replay substituted only that 40-bit block. The original receiver decoded the other 280 uncovered bits and EOM exactly. Require preserved prefix and exact agreement of the complete replay with the three proposals. 5290601 gained on the same fade and noise.

[Two later stops](extend529.py) exposed over-rejection. On 5291102 pooled stopped early while the halves were exact. On 5291104 early damaged 23 bits in block 6 while pooled and late were exact. All three agreed through the weak block. The local rule requires this agreement, two identical complete proposals and exact unfiltered replay after the same one-word substitution. The audit compares replay with the nominated pair even when pooled drops out. Both exposed cases recovered. 5291601 gained on the same fade and noise, with all three filters exact. The relaxed branch has no fresh incremental gain.

**Missed recovery.** [Candidate audit](bypass529.py) expands the original and refined closed-path lists with one- and two-bit edits around the top eight. For an existing delivery with no native recovery, exactly one disagreement in a full payload block, nonweak quality and measured delay, require the winner to beat both distinct rivals in fit and prediction at −1, 0 and +1. Verify the parser, original hash and every expected byte. Exposed 5290103 and 5290602 went from 23 and 15 errors to exact. Fresh 5291106 used payload 5291106, noise 5291206, fade 5282401. Block 1 had quality 0.337091 and lag +9. It went from 28 errors to zero at EOM 360. On the final eight captures this separate rule never activated.

On 5290102 block 3, the listed paths omitted truth. The expanded winner had errors at output positions 0, 1, 2, 5. [Enumerating all 64 tail-biting states](state529.py) with the other 34 bits fixed included truth. Its predictive ranks at the three timings were 1, 7 and 53. The winners had 0, 1 and 3 errors. All six comparison words were exact across clocks. Reject picking a clock after observing the reference.

## Two remaining wrong deliveries

[Adjacent block audit](adjacent529.py) compared native and expanded searches on identical audio. The stock output and search winner were checked against the traces.

| Seed and block | Errors first / refined / recovered | Correct word | Expanded fit winner errors |
|---|---|---|---:|
| 5291602 block 1 | 25 / 19 / 17 | Absent from native list, ≥16 bits from all eight parents. Present in expanded list | 0 |
| 5291603 block 7 | 0 / 22 / 0 | Both lists | 0 |
| 5291603 block 8 | 8 / 17 / 26 | Among top eight parents in both lists | 26 |

On block 8 the correct word beat the recovered word in held-out prediction by +59.373, +30.918 and +31.486 per thousand. Fit differences were −2.753, −11.218 and +0.670. Recovery helped and hurt on adjacent blocks despite the same lag +8 and alternate boundary winning twice. Both messages retained EOM 360. These are stock wrong deliveries that the missing-marker rule never edited.

[Shortlist test](short529.py) compares the top eight expanded parents, both search winners and the refined word. Require a unique held-out winner at all three timings. This selected the exact word on all three exposed blocks. Across 27 archived labeled blocks it changed 17, improved eight, worsened six and changed three without changing error count. Requiring the same winner under the direct-only model too missed the 5291602 repair and still worsened 4701030, 5270203 and 5270602. **Reject both unrestricted rules.** The latter block went from 8 to 27 errors. These are block comparisons only.

[Preamble check](support529.py) reproduced the original audio hashes and decisions. The four held-out folds supported the two-path fit at −8.25 samples on 5291602 and +8.25 on 5291603. The smallest normalized improvements were 17.59 and 10.26 per thousand. 5290102 also passed at +10.75 despite the timing rank reversal. [The same guard](guard524.py) rejected all 17 proposed archive changes including every improvement. This screens channel evidence, and cannot certify a payload. Test it separately from the earlier routes.

## Reproduction

Base [25903fa](https://github.com/Alex-Pennington/mARScom-modem/commit/25903fa8e6e28a7b2593c6489b4d7a9a602a57ca) and scripts through [a127a43](https://github.com/Alex-Pennington/mARScom-modem/commit/a127a43ed06e78361bbed1fa48d678b364fad1e0). Use private scratch with [528 prerequisites](blind528-results.md) through rescue528, union524-pre and the archived capture525 grids from [525](vote525-results.md), [526](clean526-results.md) and [527](fold527-results.md). The last two archive checks need these grids and paired preambles. Verify the count of 27 blocks. Skip previously completed captures and builds. Set PYTHONPATH to tests/wid0_integrity. Raw material stays outside Git.

Simulator cfe6fb9130ac96556e3358390fef26f396f9be6f, Linux x86_64 AMD EPYC, GCC 14.2.0 C++17 -O2 -static -ffp-contract=off -pthread, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0. Synthetic WID 0 SHORT at factor 2, 9600 samples/s. New independent fixtures use real-first draws, −3 dB referenced to 3 kHz, 0.5 Hz two-sigma fading, ±75 Hz and ±20 ppm, passbands 300–2700, 300–2350 or 450–2550 Hz and dual delays 0.5, 1 or 2 ms with +6, 0 or −6 dB relative power. Each script lists exact seeds and pairings. Archived controls retain their original settings. Repeated instrumentation cannot measure production cost.

```bash
umask 077
export OPENBLAS_NUM_THREADS=1
python3 "$PYTHONPATH/trace529.py" check
python3 "$PYTHONPATH/map529.py"
python3 "$PYTHONPATH/rollback529.py" check
python3 "$PYTHONPATH/rollback529.py" fresh
python3 - <<'PY'
import rollback529,trace529
for args in list(rollback529.cases('fresh'))[:3]:
    trace529.capture(*args)
PY
python3 "$PYTHONPATH/suffix529.py" check
python3 "$PYTHONPATH/suffix529.py" fresh
python3 "$PYTHONPATH/bypass529.py"
python3 "$PYTHONPATH/verify529.py" check
python3 "$PYTHONPATH/verify529.py" fresh
python3 "$PYTHONPATH/extend529.py"
python3 "$PYTHONPATH/state529.py"
python3 "$PYTHONPATH/local529.py" check
python3 "$PYTHONPATH/local529.py" fresh
python3 "$PYTHONPATH/adjacent529.py"
python3 "$PYTHONPATH/short529.py" >short529.private
python3 "$PYTHONPATH/short529.py" both
python3 "$PYTHONPATH/support529.py"
python3 - <<'PY'
import fit524
from guard524 import allow,pre
fit524.root=pre
for line in open('short529.private'):
    seed,i,b,a,change=map(int,line.split())
    if seed>5270603 or not change:continue
    print(seed,i,b,a,allow(seed) if (pre/f'{seed}.pre').exists() else 'no capture',flush=True)
PY
```

## Handoff

Prioritize private export verification when the files arrive. Until then, test whether preamble support can protect a correction inside native recovery. Start with adjacent529.py, short529.py and support529.py. Scan every complete 40-bit block that stock recovery changed on a delivered WID 0 SHORT message. Require four positive held-out preamble gains at the fitted spacing and a unique two-path predictive winner at all three clocks from the eight expanded parents, refined word and both recovery winners. Replay the changes on original audio. Require the original WID, EOM, count and identical untouched bytes. On 5291602 recover block 1. On 5291603 keep block 7 exact and recover 8. Trace why the guard rejects the archived 4710365 repair. Check 4806902, all five regressions, the 471 controls, markers and 5270602. Keep the prior routes isolated. Freeze before a small disjoint dual, single and null check varying passband, power and delay. Require an activated independent exact gain without new wrongs, exact losses, worsened blocks or null acceptance. Avoid another large local panel. Separately test whether timing from neighboring blocks resolves the 64-state rank reversal on 5290102 block 3 without looking at its label. Keep the marker withheld while earlier blocks remain uncertain.
