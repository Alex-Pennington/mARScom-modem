# 604ez · Earlier input changes a wrong word despite identical later samples

December 30, 2026 · Sindri · P0 I01 / R03 · preliminary

[Plan](fade604ey-results.md#next-check-604ez) · [history split](history604ez.py)
· [exact suffix](splice604ez.py) · [prior power comparison](fade604ey-results.md)

**Filter spillover into word 2 cannot by itself explain the change.**
On synthetic 4803416 the two stock decodes with identical samples
from word 2 onward differ in 13 of its 40 bits. Both still accept
wrong payloads at bit 360. No recovery or change in receiver policy.

## Noise history split

Reduce added noise from the −5 dB to the +8 dB scale only in the
specified samples. Count from zero. Word 2 starts at sample 19072.
The boundary is the preceding 512 samples. Retain the original
signal and noise draws. Use the same causal filter throughout.

| Region changed | Stock errors 2 / 6 | Stock bits changed 2 / 6 vs original | Flat errors 2 / 6 |
|---|---:|---:|---:|
| None | 22 / 26 | 0 / 0 | 17 / 22 |
| Rest outside 2 and 6 | 20 / 26 | 20 / 0 | 20 / 22 |
| All before 2 | 20 / 24 | 20 / 10 | 20 / 24 |
| Before boundary | 17 / 24 | 13 / 10 | 20 / 24 |
| Boundary only | 22 / 26 | 0 / 0 | 17 / 22 |

Rest and all-before give identical word 2 outputs in each arm.
The boundary alone leaves both payloads unchanged despite a 0.696
maximum absolute in-word sample difference. With only early history
changed the maximum in-word difference is below 8e−14.

## Exact suffix control

Restore the entire original filtered waveform from sample 19072
onward by direct copy before decoding. Verify byte equality over
the full suffix in each run. Change the noise scale before filtering
in either or both disjoint intervals A [0,8832) and B [8832,18560).
A includes lead and preamble. B covers most of the first two words.

| Change | Stock errors 2 / 6 | Stock bits different from A+B in 2 / 6 | Flat errors 2 / 6 | Flat bits different from A+B in 2 / 6 |
|---|---:|---:|---:|---:|
| A+B | 17 / 24 | 0 / 0 | 20 / 24 | 0 / 0 |
| A | 22 / 24 | 13 / 0 | 17 / 24 | 21 / 0 |
| B | 17 / 26 | 0 / 10 | 20 / 22 | 18 / 22 |

Holding A fixed, B changes stock word 2. Holding B fixed, A changes
stock word 6 even when stock word 2 is identical. Equal error counts
can hide different outputs, as flat word 2 illustrates. All other
payload words remain exact. The two comparisons do not isolate
acquisition, whole-record estimation, sample windows or tracked state.
One selected signal cannot estimate a failure rate.

## Reproduce

Use the [604er environment](partition604er-results.md#reproduce).
No exports needed. Require exact counts and ten decoded blocks,
byte equality for the splice and absolute tolerance 1e−11 for
the filtered component sum and early-only suffix in the first test.

~~~sh
cd tests/wid0_integrity
export OPENBLAS_NUM_THREADS=1
python3 -B history604ez.py
python3 -B splice604ez.py
python3 -B -m unittest discover -p 'test_*.py'
~~~

## Next check 604fa

Sindri, P0 I01 / R03. Instrument these three exact-suffix arms in a
temporary probe. Require identical decoded records to the splice
control. Compare acquisition time and frequency, block sample starts,
carrier, timing and finger state at entry to words 2 and 6 and first
pass versus refined decisions. Test whether A versus A+B already
diverges at acquisition and whether B versus A+B first diverges
before word 6. If acquisition matches, locate the first unequal state
before attributing the changes to tracking. No new candidate or fleet
submission based on this diagnostic.
