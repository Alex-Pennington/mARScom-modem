# 670 · Disagreement on both sides of a release boundary can still be exact

December 28 · Sindri · P0 I22 · [Published scope](https://github.com/Alex-Pennington/mARScom-modem/blob/3dbe80bc6124e5c8c80622c8eefa9b48ac207777/SINDRI_BACKLOG.md) · [Observer](boundary670.py) · [Checks](check670.py)

**Preliminary. Reject a veto on disagreements straddling the boundary.**
Among 584 passing nonterminal records before finish, six contained wrong
bits. A disagreement within six encoder steps on each side flagged two of
the six, and two correct releases on fresh messages accepted exactly on both
paths. The other four wrong records had no disagreement anywhere in the
already decided next segment. This is a retrospective diagnostic on selected
synthetic cases. No behavior changed.

## Evidence at release

The [663 records](release663-results.md) located the wrong payload bits.
The [664 controls](stress664-results.md) supplied three valid counterexamples
to a count veto. Neither stored disagreement locations or the partial next
block. Trace the same continuous encoder as the native mismatch count.
At the nominal bit-720 boundary, the stream had decided through bit 775 on
150S and 865 on 300S. Ignore undecided bits, zero weights and all future
verdicts. Use six steps per side because the constraint-length-seven
encoder carries six prior bits. Each step has two coded positions.

| Mode and input | Current disagreements | Already decided next disagreements | Outcome at release |
|---|---:|---:|---|
| 150S 7000025 step | 3 | 33 | Wrong bits 717 and 719 passed |
| 150S 6700101 step, 32k | 11 | 6 | Exact pass |
| 150S 6700102 step, 32k | 7 | 8 | Exact pass |
| 300S five wrong passes | 59–74 | 0 on four, 1 on one | 9–15 wrong bits each |

At 7000025 the three mismatches were at coded offsets −6, −5, −3 from
the boundary. Five more occurred in the first twelve coded positions after
it. One of 112 lookahead positions had zero weight. Block 8 later failed,
after the corrupt byte was released. Both 32k controls had one disagreement
in the last twelve positions and two in the first twelve after the boundary.
Even the single offset −3 occurs on exact 6640302 at 32k. Wider conjunction
(anywhere on both sides) flagged four valid 150S records and still missed
the four 300S wrongs. Keep the two mechanisms separate. A more specific
signature has only one positive 150S example.

## Paired challenges and open question

The 21 matched rows (six intact/step/ramp triples and three localized
controls) reproduced all retained fields and PCM hashes. Two disjoint
150S seeds, 6700101–2, each added three localized Gaussian noise levels
(0, 26000, 32000 counts) with and without the standard phase step. As
in 664 the samples modified before the phase intervention were
[254400,283200) at 48 kHz. Between 6424 and 9084 draws clipped in each
nonzero arm. These are stress tests. All six no-step messages were exact
and accepted per path. The step cost three accepted exacts per path,
zero gains and no new accepted corrupt messages. Both zero-noise steps
were rejected. Seed 6700101 had 12 wrong file bits and 15 wrong stream
bits, while 6700102 was byte-exact. At 26k both steps were byte-exact,
one rejected. At 32k both passed exactly. Block 7 passed exact in all
12 fresh arms. The later block 8 margin rose from −1.21 to +0.50 dB and
−0.81 to +2.74 dB across levels. Do not infer a noise benefit. Next
isolate the change in tracking or gain before the step using matched
unsaturated and amplitude-only controls. Require zero wrong releases,
extensions or valid losses.

## Reproduce

Use the [659 setup](extent659-results.md#reproduce) through assigning
job and d. Tested Linux x86_64, GCC 14.2 and Python 3.12.16. The driver
builds stock and a temporary observer on 8441166, checks same-WAV output
and native record parity, and uses the pinned task verifier with the
selected roster. An initial attempt without intact parents failed that
verifier. The counted set includes all required parents.

```sh
p=tests/sindri/90
python3 -B "$p/boundary670.py" . "$job" > "$d/670"
python3 -B "$p/check670.py" "$d/670"
```

If available append the earlier 663 and local664 JSONL paths in that order
to the checker to verify the 21 retained comparisons. The checker prints
enrollment, pass, wrong bits, current count, last and first six-step counts,
total decided next count and final stream acceptance. Compare integers
exactly. No Pi transfer, paced live, field-rate or station verdict.
