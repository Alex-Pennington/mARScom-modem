# 698 · Filtered 150L turns defeat a short timing search

December 28 · Sindri · P0 I15 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/5c536cdb5f8c92e7fd7ad7dea93d9f9c3332839a/SINDRI_BACKLOG.md)

**Preliminary x86_64 streaming diagnostic. Reject both searches and
the centered phase cutoff.** On two held-out payloads, the cutoff
would reverse all four false endings but also four of eight exact
split streams. The alternate sign damages 685 or 686 of the 686 replayed
bits on each of those four. The native stream was left unchanged.
No file, live timing, Pi or population inference.

## Real signal

[Generator](timing698.py) uses the 697 synthetic embedded inverse marker
at byte 100. Use a 257-tap Hamming FIR at 300–3300 Hz after applying
each phase pattern and optional gain dip. Round to int16 at half scale.
The dip reaches gain 0.08 five samples after each half-frame boundary
from frame 36 with a 24-sample half-width. Smooth the binary phase
command by a moving average before analytic rotation on ramp arms.
Every decoder comparison pairs native and observed stream output on the
same PCM. Four intact controls per panel gave 300 exact bytes at offset
zero, outside selection. The other arms selected offset four.

On seeds 6980101 and 6980102, include abrupt and 20-sample transitions.
Search a common offset −10 to +10 samples around 492 generated joins,
frames 40–285. Take the minimum normalized lag-one product or the maximum
lag-12 product. Lag 12 spans 0.45 carrier cycles at 1800 Hz. A sign
change should raise this normally negative correlation. Both orderings
fail even with the generator clock available.

| Native outcome | Arms | Minimum lag 1 | Maximum lag 12 |
|---|---:|---:|---:|
| Wrong sustained | 8 | 0.869911 to 0.885888 | −0.301747 to 0.240592 |
| Exact split | 16 | 0.716159 to 0.938641 | −0.015046 to 0.744116 |

## Analytic phase

[Audit and alternative](check698.py) recomputes both real scores
with scalar products. At each join take the analytic sample six samples
later times the conjugate six samples earlier. Remove 0.9π radians,
sum the real part and divide by the sum of product magnitudes. At the
nominal center, exact splits reach 0.336307 and wrong sustained inputs
start at 0.405948. At +2 samples those limits cross (0.362986 vs
0.220773). This retrospective FFT uses a guard and transmitter timing.
It is unsuitable as evidence of pre-release availability.

[Held-out test](hold698.py) freezes the midpoint 0.3711275 and tests
32-sample ramps on 6980201 and 6980202. Above the threshold predicts
a switch on offset four. All four sustained arms scored 0.392065–0.842330
and passed 90 then 10 wrong bytes before finish with an explicit marker.
Both split types without dips scored 0.595197–0.646133 and were also
flagged despite exact 300-byte delivery. All four exact splits with
dips scored below 0.072. Do not retune. Group the arms by payload.

On 6980202 both sustained outputs differed in 799 of 800 bits. XOR
with truth gave 0xfb then 99 bytes of 0xff. A byte complement leaves
bit 2 wrong, consistent with [642](inversion642-results.md). Other-sign
prefix replay had zero errors, which cannot establish full delivery.
I16 missing-marker LAST remains a separate open issue.

## Reproduction

Use [679 tools](state679-results.md#reproduction), Python 3.12.16,
NumPy 2.3.5 and SciPy 1.17.0 on little-endian Linux. Retain outputs
only in scratch. No need to rerun saved panels.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1
python3 -B "$p/timing698.py" "$d/r652/stock" "$d/state" "$d/timing" > "$d/t698"
python3 -B "$p/check698.py" "$d/timing" "$d/t698"
python3 -B "$p/hold698.py" "$d/r652/stock" "$d/state" "$d/held" > "$d/h698"
python3 -B "$p/verify698.py" "$d/held" "$d/h698"
```

Expect 28 and 16 arms. [Independent FFT check](verify698.py)
also verifies release order, masks and all four adverse predictions.
Score tolerance 0.000000051 against the seven-place logs. Next inspect
the two join directions separately. Pooling data-to-probe and
probe-to-data joins may conceal opposite phase rotations.
