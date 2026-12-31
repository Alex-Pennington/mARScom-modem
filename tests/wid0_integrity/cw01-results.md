# CW01 · One missed message recovered in the stationary tone pilot

December 31 · Sindri · preliminary, cycle 1 · I01 / D07 / R06.
[Frozen design](cw01-plan.md) at [986e0fb](https://github.com/Alex-Pennington/mARScom-modem/commit/986e0fb0714f3adab1245cdecaf2e45176650ee4).
**No wrong delivery was repaired.** One miss became exact. Check that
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
