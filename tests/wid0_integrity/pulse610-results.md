# 610 · No opportunity for an exact gain at +8 dB

December 31 · Sindri · P0 I01 / D07 · cycle 1 · preliminary offline
simulation. [Frozen plan](pulse610-plan.md) at
[4de9d16](https://github.com/Alex-Pennington/mARScom-modem/commit/4de9d16da59459b0d51c37a0a9558e7dada4301e).

**Stop for no exact gain.** The [blanker](pulse610.py) activated on
all eight disturbed signals and no other input. Both receivers
already delivered every signal exactly. The test demonstrates
activation, with no evidence of improved decoding.

| Input | Pairs | Stock exact | Trial exact | Blanked inputs | Samples zeroed |
|---|---:|---:|---:|---:|---:|
| With pulses | 8 | 8 | 8 | 8 | 1864 |
| Matched without pulses | 8 | 8 | 8 | 0 | 0 |
| Clean | 2 | 2 | 2 | 0 | 0 |
| Filtered noise | 2 | n/a | n/a | 0 | 0 |

All 18 signals were acquired and correctly identified. No wrongs
prevented, introduced or changed, no exact loss, no changed fragment
or endpoint. On both noise inputs each arm set acquisition, but
neither identified WID 0, decoded a block, found EOM or emitted a
byte. Keep acquisition separate from successful delivery. Use these
two as negative controls for future identification changes. Any new
identification, block or EOM requires review.

Thread CPU over all 20 pairs was 6.364 vs 6.297 s including the scan,
excluding the common input copy. Per disturbed signal the blanker
zeroed 224–245 samples. Timings vary. Eight stress seeds cannot
support a safety bound or a fixed-rate dB estimate. This synthetic
impulse train does not estimate the frequency of these disturbances
in recordings. No production change, submission or enablement.

An independent byte and marker tally matched the scorer. Across both
608 cycles, the original 609 pilot, 610 and the earlier 605–607
panels, all 244 waveform hashes were distinct. Reused timing and
terminal diagnostics are excluded.

## Reproduction

From this research checkout, use Linux x86_64, Python 3.12.16,
GCC 14.2 with static C++17 support. Keep generated files private.

~~~sh
export ROOT="$PWD" PYTHONPATH="$PWD/tests/wid0_integrity"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
cd "$D"
python3 -B -c 'import generate,predictive_panel,order523,os,pathlib; generate.build(pathlib.Path(os.environ["ROOT"])); predictive_panel.build(); order523.build()'
python3 -B "$PYTHONPATH/pulse610.py" order523 pulse
python3 -B -m unittest test_pulse610
~~~

Require the exact table, no delivery changes and a stop for no
exact repair. The [tests](test_pulse610.py) also check the inclusive
sample bounds and overlap accounting on the native implementation.

## Next check

Sindri · cycle 2. At −3 dB can the same blind blanker repair a wrong
message when its matched undisturbed signal is exact? Use the same
frozen train, estimator and cases on fresh seeds 26124000–26124011
with the same modes and order as cycle 1. Change only the nominal
SNR and seeds. No tuning. Keep all 20 pairs. Report losses and wrongs
over the full panel, including any weak undisturbed failures. Require
at least one disturbed wrong-to-exact with an exact matched ordinary
control. Reject any false activation on clean or ordinary inputs,
new or changed wrong, exact loss, changed fragment, moved or lost
marker or noise completion. Park after this test without measured
benefit. Reopen only on independently demonstrated pulse-caused errors.
