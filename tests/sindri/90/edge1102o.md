# 1102o · Do prior D1/D2 probes hide errors in the next block?

December 31 · Sindri · R34 · [modem #102](https://github.com/Alex-Pennington/mARScom-modem/issues/102).
Use the [1102n](visible1102n.md) pin, stock power ten, four full
600S blocks and supplied claims on disjoint 11025000–03 at 5 dB,
11025004–05 at 6 dB and 11025006 clean. Change only the soft
gain and noise estimate by duplicating current probes at the start
of a block exactly as at frame zero. Compare first-frame separation
before and after. Require unchanged separation elsewhere.

On each signal score the exact claim and one bit-24 error per block.
This remerged event has two changes in the first frame and eight
visible in all. Block one is the negative location control. Require
zero new wrong credit or lost true approval and improved whole
verdicts before further validation. A separation change alone cannot
qualify. No default or receiver change.

## Decision

**Hold.** In this [frozen comparison](https://github.com/Alex-Pennington/mARScom-modem/blob/ca1078680bae43c2cd6dae3101c6885c9bc6e319/tests/sindri/90/edge1102o.md)
the separation estimate increased at all 21 affected block starts
but no verdict or byte count changed on 35 pairs. Both versions
approved the wrong claim at 5 dB, 11025003, second block, bit 24
within the block. Byte 48 differed, yet all 180 bytes were credited.
The separation at this frame went from 1.77 to 10.06 in units of
noise power. This is evidence against using the soft estimate change
alone to resolve the observed integrity problem.

| Level | Median separation at the three later starts per signal | True approvals | Wrong approvals at later blocks | Wrong approvals in block one |
| --- | ---: | ---: | ---: | ---: |
| 5 dB | 2.06→14.51 | 4→4/4 | 1→1/12 | 0→0/4 |
| 6 dB | 3.17→23.66 | 2→2/2 | 0→0/6 | 0→0/2 |
| Clean | 6.24→about 16.8 million | 1→1/1 | 0→0/3 | 0→0/1 |

Clean residuals are nearly zero. The large ratio is not a dB gain.
No abstentions, new wrongs, corrections or losses. All hard decisions
and all soft counts and separations outside those frames matched.
The shifted estimate changed no whole approval on seven independent
signals. Claims within each are dependent. One supplied false approval
survived on eight visible changes, outside the three minimum positions
in [1102n](visible1102n.md#decision). Retain it as a separate regression
control. No inference about spontaneous wrong deliveries, fades, the
reported 488-case set, or live decoding. CPU 2.293→2.342 process
seconds in the comparison harness only. No RSS estimate.

Park this R34 cycle pending a disjoint case where the estimate actually
changes a verdict. Keep #102 open. For I28, a position-specific check
must also address above-minimum errors. No ARM candidate or modem change.

## Reproduction

Follow the [1102m setup](prefix1102m.md#reproduction) through compiling
the transmitter only. Use the pinned, unedited scripts. The [runner](edge1102o.py)
checks the blob and builds the alternative soft calculation in memory.

~~~sh
python3 -B "$p/edge1102o.py" "$d" "$d/control" > "$d/edge.log"
python3 -B "$p/edge1102o.py" score "$d/edge.log"
(cd "$p" && python3 -B -m unittest test_edge1102o)
~~~

Expect 35 pairs, an empty list of changes and two tests. Score columns
give level, arm (4 stock, 5 block-local), group (−1 exact, 0 first
block, 1 later), claims, approvals, abstentions, and wrong credits.
The arm order alternates by claim. The first local harness attempt
stopped before scoring any pair because it expected soft observations
during a hard-only pass. That pass now returns unchanged.
