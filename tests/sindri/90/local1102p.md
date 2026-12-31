# 1102p · Does a competing bit explain the observed data better?

**December 31 · Sindri · I28 cycle 2 · [#99](https://github.com/Alex-Pennington/mARScom-modem/issues/99)**

[Reducing assumed visibility everywhere](visible1102n.md#decision)
lost three true approvals. [Changing only the first frame](edge1102o.md#decision)
left a false approval with eight visible symbols. Test a localized
alternative on the same [#103 baseline](https://github.com/Alex-Pennington/mARScom-modem/commit/72a898d52a8a1a57498c37c11ad4fbe145e53480).
This is an offline playback test on supplied claims. It does not measure
spontaneous receiver errors or release a new payload.

## Freeze before collecting

Use the 1102n noise convention and fixed-timing harness. Four complete
600S blocks without EOM, 180 bytes. For each block change exactly one
input bit at 258, 335, 336 (six observed symbols), 24 (eight at the
block-edge control), or 7 (ten, full visibility). Add the exact claim
once per waveform. Check all changed symbol locations against the
transmitter. Each case gets a stock and trial run with identical input,
alternating order, both parser settings and a failed-receiver guard.
No tuning between groups.

| Group | 5 dB | 6 dB | Clean |
| --- | --- | --- | --- |
| Initial | 11026000–03 | 11026004–05 | 11026006 |
| Held out | 11026010–13 | 11026014–15 | 11026016 |

Run the held-out group unchanged unless there is a safety failure in
the first group. Keep exact, wrong, abstention, wrong partial credit,
CPU and peak memory counts separate. Count claims within one signal
as dependent. Leave prior cases out of fresh totals.

## Rule and decision

Keep stock power ten and every existing rejection. Only for an otherwise
fully approved claim, test all 126 single input flips per block which
remerge inside it and have fewer than ten visible changes. Ignore the two
unread frames. Estimate complex gain and noise as in the last-bits check,
reset at block starts. Compare each BPSK point and its opposite using
the difference in squared residuals divided by noise power, capped at
±10 per symbol. Sum on the affected symbols only. Withhold all credit
if any alternative beats the claim by at least ln(504 / 10⁻⁶). This is
a fixed comparison threshold, not a calibrated error probability.
No bit repair, waveform selection or use of transmitted bytes in the
decision. Do not alter non-full decisions. Report any residual failure.

Require fewer false whole approvals including a fresh prevention on
held-out data, no false approval remaining, no new wrong credit or
wrong partial credit, no exact loss, no failed-receiver promotion,
identical strict and ordinary decisions and complete clean controls.
No broadening if unsuccessful. Keep the underlying issue open.

## Decision

**Preliminary pass for the localized playback veto.** No live or
modem change. [Frozen before collection](https://github.com/Alex-Pennington/mARScom-modem/blob/c3f3d24bc9aab77363b8f32c04315901ad82c77e/tests/sindri/90/local1102p.md).
The trial withheld five false whole approvals on three signals.
Each strongest alternative identified the exact changed block and bit.
It returned zero credit on those claims, without recovering any bytes.

| Group | Wrong approvals at six visible | Eight visible | Ten visible | True approvals |
| --- | ---: | ---: | ---: | ---: |
| Initial | 2→0/84 | 1→0/28 | 0→0/28 | 7→7/7 |
| Held out | 1→0/84 | 1→0/28 | 0→0/28 | 7→7/7 |

All five changes occurred at 5 dB. Initial 11026000 block 2 bit 24
and 11026002 blocks 0 and 1 bits 336 and 258. Held-out 11026010
block 3 bits 258 and 24. Zero based. That same signal's block 3
bit 336 already abstained at 177 bytes, just short of the wrong byte.
Abstentions 1→6/294. No wrong partial credit, new wrong approval,
exact gain or loss. All 294 pairs complete. No change at 6 dB or
on clean controls. Both parser settings agreed throughout.

Only one of seven held-out signals had a prevention. For three
beneficial signals and no adverse one overall the two-sided exact
sign probability is 0.25. The 95% two-sided exact upper limit for
zero exact losses in 14 independent signals under a common rate is
23.2%. Signals differ by level. Counts per claim are descriptive.
This deliberately selected error family excludes most possible errors.
No claim of general safety, sensitivity, recording or decoder gain.

Process CPU 23.818→23.164 s for comparisons, excluding generation
and child processes. Peak shared RSS 115,856 KiB. No speed claim.
[Python trial](local1102p.py) consumes soft observations only for
approved claims. [Scalar port](scalar1102p.py) receives the same
observations rotated by the claimed point and reference probe.
It uses the equivalent difference −4 Re(y conj(g)) for BPSK.
Unit checks compare event indices and peak scores on independent
known soft vectors. No production defaults changed.

## Reproduction

Use Linux x86_64, GCC 14.2, Python 3.12.16, NumPy 2.3.5 and SciPy
1.17.0 with the research checkout and #103 available. Run

~~~sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
p=tests/sindri/90
d=$(mktemp -d)
main=72a898d52a8a1a57498c37c11ad4fbe145e53480
git archive "$main" third_party/m110-modem/src third_party/m110-modem/test/rx/reencode_check.py tools/content_check.py | tar -x -C "$d"
g++ -std=c++17 -O2 -I"$d/third_party/m110-modem/src" "$p/symbols1102l.cpp" -o "$d/control"
python3 -B "$p/local1102p.py" "$d" "$d/control" "$d" 0
python3 -B "$p/local1102p.py" "$d" "$d/control" "$d" 1
python3 -B "$p/local1102p.py" score "$d" 2
(cd "$p" && python3 -B -m unittest test_local1102p)
~~~

Expect 14 seed summaries, safe and preliminary pass both true on
the combined set, four tests. Fixed timing and injected claims,
sparse blob-verified checkout. No fresh full-clone or suite claim.

## ARM64 scope

Sindri owns one Pi-only component validation on independent
post-equalizer inputs. Test the exact scalar rule with controlled
stock approval versus the veto and preserve refusals separately.
One clean smoke and 32 independent seeds 11027000–31, alternating
5 and 6 dB. Include six- and eight-symbol changes in each block,
exact controls and explicit refusals. Reject on any exact veto,
promotion of a refusal or missed controlled change. Keep numerical
and performance results separate from this playback study. This
isolates the scoring function. It cannot establish stock error rates,
rerun the front end or verify interoperability. No breakthrough.
