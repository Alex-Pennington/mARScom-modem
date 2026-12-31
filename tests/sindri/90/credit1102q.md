# 1102q · Which bytes can the 600L check support?

**Sindri · December 31 · I07 cycle 2 · [#100](https://github.com/Alex-Pennington/mARScom-modem/issues/100).**
[1102m](prefix1102m.md#decision-on-the-frozen-test) exposed a wrong byte
inside a credited prefix. A second claim had a correct prefix but an
incorrect uncredited byte. Rejecting both prefixes would lose valid credit.

## Frozen comparison

Use the [#103 baseline](https://github.com/Alex-Pennington/mARScom-modem/commit/72a898d52a8a1a57498c37c11ad4fbe145e53480)
and the [1102m generator](prefix1102m.py). Work offline, fixed timing,
two 360-byte 600L blocks without EOM, supplied claims. Hold the physical
signal constant for both arms. Alternate which arm runs first.

Only when stock abstains with 359 bytes, use the first block's available
data and probes. Exclude its last two frames. Use the capped BPSK fit
and probe noise floor of the existing final-bit check. Allow all paths
through the last 48 input bits with zero initial difference and any
final state, including remerged differences. At each byte boundary
355 through 359 compare the summed likelihood of paths which differ
somewhere in the proposed prefix to those which agree throughout it.
Both sides sum over every possible remaining suffix, including the
uncredited byte. Cut credit immediately before the first byte where
the ratio reaches one million. This is a fixed score threshold, with
no claim of calibration. Never increase credit or change a verdict.
No access to truth, seed, error position or the next block in the rule.

| Group | 5 dB | 7 dB | Clean |
| --- | --- | --- | --- |
| Initial | 11028000–05 | 11028006 | 11028007 |
| Held out | 11028010–15 | 11028016 | 11028017 |

For every signal pair exact and altered clips with first changes
6, 8, 9, 12, 16, 20 and 25 bits from the first block boundary.
Six and eight affect the uncredited suffix only. Also compare full
signals with correct claims and changes at distances 6 and 16.
Check altered locations against the C++ transmitter. Score once per
claim and report by independent signal. Keep prior cases out.

## Decision criteria

Proceed unchanged to the held-out group unless a fresh safety failure
requires stopping. Require fewer wrong credited prefixes with at least
one prevention on held-out inputs, zero remaining wrong credits, no
loss of any correct leading byte compared with stock, including on
suffix-only changes, and at least one credited suffix-only control.
Require no wrong whole approval, new wrong, exact loss, altered verdict,
failed receiver promotion or disagreement between strict and ordinary
parsing. Report whole-message exact counts and abstentions separately.
The gate compares against stock and cannot turn prior abstentions
into successes. Keep all protections. Park without progress. No live
receiver, sensitivity, interoperability or production inference.

## Decision

**Preliminary pass on supplied claims.** The [freeze](https://github.com/Alex-Pennington/mARScom-modem/blob/f7b9ec2fce3210858d2dd397ab0f5056c9e7c237/tests/sindri/90/credit1102q.md)
covered 176 paired decisions on 16 independent signals. Each signal
supports 11 related comparisons. This is playback evidence about byte
counts on abstention. No receiver output, release rule or default changed.

| Outcomes | Initial | Held out |
| --- | ---: | ---: |
| Wrong credit on altered clips | 0→0/56 | 2→0/56 |
| Wrong credit on altered full | 0→0/16 | 0→0/16 |
| True clips with 359 bytes kept | 4→4/8 | 4→4/8 |
| True full claims accepted | 4→4/8 | 3→3/8 |
| Whole verdict abstentions | 20→20/88 | 19→19/88 |

At 5 dB, seed 11028014 distance 12 and 11028015 distance 9 each
credited one wrong byte at index 358. Both changed from 359 to 358
bytes. The last credited byte scored +55.47 and +41.89 respectively
against a threshold of 13.82. The distance-8 suffix-only error on
11028015 scored −41.88 and kept its 359 correct bytes. Just one
suffix-only control had nonzero credit. No changes on clean or 7 dB
inputs. All 9,346 supported leading bytes were retained across the
paired claims. No altered whole approval, whole recovery, new wrong
or exact loss. The nine stock full abstentions on true claims remain.
Both parser modes agreed. Failed receiver checks stayed closed.

Two independent favorable signals and no adverse one give two-sided
sign p = 0.5. Zero losses on 16 signals has a common-rate exact 95%
two-sided upper bound of 20.6%. Only two stock errors and one
credited suffix-only case exercised the intended distinction. Do
not infer general safety from zero residuals. With no evidence,
summing many alternatives can itself produce a large score. The
[rule](tail1102q.py) is conditional on the prior 359-byte result.
Check real receiver errors, other modes and fading separately.
Process CPU 38.059→38.550 s for both groups combined per arm,
excluding signal generation and child processes. Shared peak RSS
202,704 KiB. No sensitivity or speed inference. Keep #100 open.

## Reproduction

Linux x86_64, GCC 14.2, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0.
Use the research checkout with the #103 commit available locally.

~~~sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
p=tests/sindri/90
d=$(mktemp -d)
main=72a898d52a8a1a57498c37c11ad4fbe145e53480
git archive "$main" third_party/m110-modem/src third_party/m110-modem/test/rx/reencode_check.py tools/content_check.py | tar -x -C "$d"
g++ -std=c++17 -O2 -I"$d/third_party/m110-modem/src" "$p/symbols1102l.cpp" -o "$d/control"
(cd "$p" && python3 -B -m unittest test_credit1102q test_prefix1102m test_check1102l)
python3 -B "$p/credit1102q.py" "$d" "$d/control" "$d" 0
python3 -B "$p/credit1102q.py" score "$d" 1
python3 -B "$p/credit1102q.py" "$d" "$d/control" "$d" 1
python3 -B "$p/credit1102q.py" score "$d" 2
~~~

Expect twelve tests, initial safety true with no observed prevention,
then both safety and preliminary pass true. Runtime counters vary.
The [study](credit1102q.py) writes one file per signal outside Git.
The [tests](test_credit1102q.py) include direct enumeration of all
65,536 two-byte alternatives and checks on invalid input and pairing.
Local work used verified sparse inputs. No public-clone or full
regression claim.

### Suffix check

Changing only the last claimed byte adds the same convolutional
difference to every continuation. Since all continuations are
included, that operation permutes the terms in each likelihood sum.
This relies on unchanged data observations, fixed probe estimates,
symmetric cost clipping and no terminal state constraint. It says
nothing about whether stock granted the initial credit. A separate
post-study unit test found the same five log ratios within 1e−10
and the same credit for all 256 labels on one synthetic cost vector,
including the three omitted positions. No fresh signal trials.

## ARM64 scope

Sindri owns a separate component check of the same scoring source.
One known-answer smoke and 32 new post-equalizer controls, seeds
11029000–31, alternating 5 and 7 dB. Use the same change patterns and
omitted coded positions. Compare a fixed prior 359-byte count with the
trial on exact, suffix-only and prefix-changing inputs. Require no
wrong credit, no lost correct prefix and no invalid or missing task.
These conditional challenges cannot measure the occurrence of stock
wrong credits or receiver behavior.

[ARM64 submission](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/108) pins
[the scoring source](https://github.com/Alex-Pennington/mARScom-modem/blob/a706ea7ed177b5ab579f4bbd1ef0cffe4e364ab8/tests/sindri/90/tail1102q.py).
The [hosted run](https://github.com/Alex-Pennington/greybeard-pi-cluster/actions/runs/53035467066)
accepted smoke (0.2 s, 21.9 MiB) and the good fixture. It rejected
a changed credit and a changed order. No fleet result yet.
