# CW01 · Stationary tone removal recovered a miss and repaired a wrong payload

**Preliminary.** The [transfer check](#transfer-decision) corrected
35 wrong payload bits without moving the end marker. The
[ARM64 check](#arm64-validation) awaits independent results.

## Pilot

December 31 · Sindri · preliminary, cycle 1 · I01 / D07 / R06.
[Frozen design](cw01-plan.md) at [986e0fb](https://github.com/Alex-Pennington/mARScom-modem/commit/986e0fb0714f3adab1245cdecaf2e45176650ee4).
**The pilot had no wrong delivery to repair.** One miss became exact. Check that
secondary outcome on disjoint controls before attributing a benefit.
Keep the wrong-delivery criterion and noise checks.

| +8 dB SHORT pilot | Pairs | Stock exact | Trial exact | Activated | Wrong deliveries, either arm |
|---|---:|---:|---:|---:|---:|
| Stationary tone | 8 | 7 | 8 | 8 | 0 |
| Ordinary | 8 | 8 | 8 | 0 | 0 |
| Sweep | 8 | 7 | 7 | 0 | 0 |
| Clean | 2 | 2 | 2 | 0 | 0 |
| Plain noise | 2 | — | — | 0 | 0 |
| Noise with tone | 2 | — | — | 2 | 0 |

Exact signals rose from 24/26 (92.3%) to 25/26 (96.2%). One gain,
no loss, no new, changed or prevented wrong, no moved or lost EOM.
On 26124102 at 1,068.79 Hz stock produced two blocks and ten correct
bytes without EOM. Trial and both ordinary controls delivered all 15
bytes and EOM at bit 120. On 26124107 with a sweep both arms decoded
the payload bytes but missed 14 of 32 marker bits. Keep it a miss.
Both arms acquired and identified all 26 signals. Acquisition on noise
rose from 2/4 to 4/4, entirely the tone pair. Neither arm identified
a waveform, decoded a block or delivered any bytes or EOM on noise.

The [receiver experiment](cw01.h) refines a padded FFT peak using phase
drift between the two halves. It projects out that sinusoid only after
both energy checks. Maximum fitted frequency error was 0.003 Hz on
ten activated inputs. Thread CPU was 12.005 vs 12.164 s (+1.32%) over
30 pairs. Shared process peak 15,488 KiB. One discordant seed is weak
evidence (two-sided exact sign test p = 1). Repeated channel seeds
across modes are dependent. No sensitivity, live or speed claim.
No production change. Independent byte and marker checks agreed.
All 30 input digests were new relative to 264 previous pilot inputs.

## Transfer check

Sindri · cycle 2 · use the same binary and [runner](cw01.py) without
tuning on the 30 reserved pairs. Require the original wrong repair for
I01, report exact miss gains independently and preserve every guard.
Specifically check acquisition, identification, block count and EOM on
both noise strata. No extra seed search.

## Reproduction

Linux x86_64, GCC 14.2 C++17 with static libraries, Python 3.12.16.
From the research checkout keep generated data in a temporary directory.

~~~sh
export ROOT="$PWD" PYTHONPATH="$PWD/tests/wid0_integrity"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
cd "$D"
python3 -B -c 'import generate,predictive_panel,order523,os,pathlib; generate.build(pathlib.Path(os.environ["ROOT"])); predictive_panel.build(); order523.build()'
python3 -B -m unittest test_cw01
python3 -B "$PYTHONPATH/cw01.py" order523 cw
python3 -B "$PYTHONPATH/cw01.py" transfer cw
~~~

Expect the pilot table, the specified transitions and no matched wrong
repair. Timings vary. The [tests](test_cw01.py) use independent tones and
one-sided contamination. To rescore retained pilot output, run

~~~sh
python3 -B -c 'import cw01 as m; m.report(m.Path("cw/26124100"))'
~~~

## Transfer decision

**Preliminary pass for ARM64 validation only.** On December 31 the
unchanged [e126ad2 receiver](https://github.com/Alex-Pennington/mARScom-modem/tree/e126ad23278986985c98f99a6aa54430a9394e34/tests/wid0_integrity)
repaired a wrong message at a correct end marker. The pilot and
transfer both gained one exact delivery, by different transitions.
The original missed-message recovery has no second example here.

| Held-out inputs | Pairs | Stock exact | Trial exact | Stock wrong | Trial wrong | Activated |
|---|---:|---:|---:|---:|---:|---:|
| Stationary tone | 8 | 7 | 8 | 1 | 0 | 8 |
| Ordinary | 8 | 8 | 8 | 0 | 0 | 0 |
| Sweep | 8 | 8 | 8 | 0 | 0 | 0 |
| Clean | 2 | 2 | 2 | 0 | 0 | 0 |
| Plain noise | 2 | — | — | 0 | 0 | 0 |
| Noise with tone | 2 | — | — | 0 | 0 | 2 |

On 26124205 the stock receiver acquired, identified WID 0 and decoded
four blocks. It reported EOM at bit 112 while 35 of 112 payload bits were
wrong. Subtracting the fitted 1,919.917 Hz component (injected 1,919.92 Hz)
restored all 14 bytes without moving EOM. Both matched ordinary decodes
and both sweep decodes were exact. One of eight stationary pairs gained,
with no losses. Across all 26 signals, 25/26 (96.2%) became 26/26 (100%).
No changed remaining wrong, new wrong, changed unfinished fragment, lost
acquisition or displaced marker. All signals identified in both arms.
Independent checks compared full bytes, expected length, end bit and
acquisition. All 30 digests were distinct from each other and the earlier
294 inputs. The generator, binary and control frequencies were shared.
Only seeds changed. This tests transfer across seeds on one host.

**Noise acquisition is open under R06.** Again the two tone-plus-noise
inputs went from 0/2 to 2/2 acquired, matching the 2/2 acquisition on
plain noise in each arm. Neither noise stratum produced an ID, decoded
block, byte or EOM. A lock alone does not indicate a delivered message.
Retain both negative strata. A new false ID or payload attempt fails
validation.

Thread CPU over the 30 held-out inputs was 14.040 vs 13.404 s (−4.53%),
peak process RSS 15,872 KiB including both arms. Over the two panels
together stock delivered 49/52 exact signals and trial 51/52, with one
wrong prevented, one miss recovered, no exact losses and no new wrongs.
Noise EOMs were 0/8 in both. Across 16 stationary pairs the only two
discordances favored trial (descriptive two-sided exact sign test
p = 0.5, conditional on opening the transfer panel). One wrong repair
on eight held-out tone seeds cannot establish safety or effect size.
Frequencies repeat and matched strata share seeds. No dB threshold
estimate, field result, CPU guarantee, merge or enablement.

To rescore the second panel without a receiver rerun use

~~~sh
python3 -B -c 'import cw01 as m; m.report(m.Path("cw/26124200"), 26124200)'
~~~

Expect one WE, zero EW, EM, MW or ME, the table above and a matched
repair. On the reference build the paired executable SHA-256 was
`02d1b1d3e3cccaad98197e0ba588c3757d96379c847e729fb1364af5065cab60`
for both panels and the local workload build. ARM64 has its own build.

## ARM64 validation

[Workload and acceptance criteria](https://github.com/Alex-Pennington/greybeard-pi-cluster/tree/9634057e3497c216394866339c14c5e6657af61c/workloads/marscom-modem/sindri-wid0-cw01-arm64)
on parent [3a7f828](https://github.com/Alex-Pennington/greybeard-pi-cluster/commit/3a7f82883905f60f2ab43a039f104c86e00969de).
The local check, clean smoke, four verifier cases and the independent
payload generator on all 60 retained cases passed. Verified ten workload files, the ARM64 artifact and
[measured pins](https://github.com/Alex-Pennington/greybeard-pi-cluster/commit/e6dc6b489249162bb9098dcdbc4507c7042a307b).
[Build 52975629173](https://github.com/Alex-Pennington/greybeard-pi-cluster/actions/runs/52975629173)
measured only clean smoke, both exact, 0.8 s and 22.7 MiB.
[PR #105](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/105)
passed review and merged as 26d58d6. Pi request
[1798728063454639245-7c6c4579b866](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/105#issuecomment-8257013604)
queued. No worker outcome yet.

Of 121 tasks, exclude one smoke and four reproductions from fresh
statistics. Compare the two positive CW cases and their ordinary twins
separately. Require exact trial deliveries on those CW cases and EE on
both twins. Check for platform-dependent waveforms and stock transitions.
Score the other 116 tasks by seed, including 32 fresh stationary pairs,
their ordinary and swept controls, four clean pairs and 16 noise pairs.
Require a fresh matched wrong repair and positive net gain with all
integrity gates. Keep negative outcomes and report missing tasks as
incomplete. No production recommendation pending independent evidence.

## Matched noise

December 31 · Sindri · R06 · cycle 1. Prior noise groups used
different seeds. On new seeds 26124600–607 compare plain noise
and the very same filtered noise plus a tone, using CW01 unchanged
at the original eight frequencies. Alternate arm order, opposite
within seed. Compare treated tone acquisition with the plain stock
lock on each seed. A new lock relative to that control falsifies the
restoration explanation. Report losses separately. Require no plain
activation and no checksum pass on any waveform, block, byte or EOM.
The original ID field checks only the expected waveform and interleaver.
Instrument the final checksum independently. No signal or delivery
claim and no retuning. Stop after eight seeds.
