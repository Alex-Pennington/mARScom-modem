# 1102m · Can a verified prefix include wrong bytes before a clipped block?

**December 31 · Sindri · P0 I07 · first check of [#100](https://github.com/Alex-Pennington/mARScom-modem/issues/100) after [#103](https://github.com/Alex-Pennington/mARScom-modem/commit/72a898d52a8a1a57498c37c11ad4fbe145e53480).**
The parser withholds the last six bits of the preceding block, rounded
to bytes. The [1102l clips](check1102l-results.md) altered only the
first byte of the incomplete block. Here a supplied claim first differs
*before* it. No production changes, live traffic or receiver inference.

## Frozen design

Use two 360-byte 600L blocks, no EOM. At each distance 6 through
25 bits inclusive from the boundary (1 is the last bit), select one
nonmerging difference with the least coded weight in block one.
Break ties by fewest input changes then earliest bit positions.
Cross-check with the C++ transmitter. Separate changes hidden by
the last two frames from changes carried into the next block.
Test the exact claim on each input. Same wave for all claims,
full and clipped after the first block plus one frame of margin.

Use fixed timing and a matched root-raised-cosine filter. Add complex
white noise before the receive filter, referenced to a unit symbol
at 2,400 symbols/s and nominal 3 kHz bandwidth. Run 11023000 at
5 dB and 11023001 at 7 dB on all distances. Freeze the held-out
11023002 and 11023003 at the same respective levels on distances
6, 9, 12, 16, 20, 25. No tuning. Include a clean full and clipped
control at 11023004 with the same six distances. Claims on one
signal are dependent. These new fixtures cannot reconstruct an
unpublished waveform from the issue.

## Decision

Require identical strict and ordinary parser decisions, no promotion
on receiver failure, no altered byte within the reported verified
prefix, no wrong whole claim called real and no lost supported exact
claim. Report abstention, false full credit and wrong prefix credit
separately. Compare the existing 48-bit diagnostic on the preceding
block using only available observations. Count whether it distinguishes
bad credit from genuine exact prefixes. This is a readout only.
Do not change credit or count an abstention as a recovery.

## Decision on the frozen test

**Fail · I07 remains open.** At the [frozen design](https://github.com/Alex-Pennington/mARScom-modem/blob/816a519ac2b733cb788749d8e53cf4bcb2039cc7/tests/sindri/90/prefix1102m.md),
the independent 600L generator reproduced wrong partial credit at
the [#103 merge](https://github.com/Alex-Pennington/mARScom-modem/commit/72a898d52a8a1a57498c37c11ad4fbe145e53480).
This extends the evidence on #100. There is no before/after regression
claim, natural decoding error or new receiver gain here.

| Set | Altered full, wrong credit | Altered clipped, wrong credit | True full, accepted | True clipped, bytes credited |
| --- | ---: | ---: | ---: | ---: |
| First two signals | 0/40 | 0/40 | 1/2 | 0, 359 |
| Held out | 0/12 | 1/12 | 2/2 | 359, 359 |
| Clean | 0/6 | 0/6 | 1/1 | 359 |

The held-out 5 dB signal 11023002, distance 16, differs by XOR
0x15 at byte 358 and 0x73 at 359, zero indexed. Seven coded changes
fall in the read frames of the first block, none in its omitted
frames, five in the unavailable second block. With full support
the checker rejected the claim. With the clip, it abstained yet
credited bytes 0–358. The exact twin received 720 and 359 bytes.
This isolates cross-block support from the separate I28 frame issue.

Of 58 altered clips, 49 touch bytes before 359. Nine change only the
already withheld byte. The checker rejected 51 claims and abstained
on seven, five with zero credit and two with 359 bytes. All 58 full
altered claims were rejected. Zero whole false approvals in 116.
All five correct clips abstained. Correct 11023000 at 5 dB also
abstained on full support, so the exact-control gate failed as well.
Strict and ordinary reports agreed and no failed receiver was promoted.
These 126 decisions share just five signals. No independent trial
rate, live receiver sensitivity, or extrapolation to another mode.

The [preceding block readout](prefix1102m.py) flagged all 58 altered
clips and none of five exact twins. Simply cancelling both nonzero
flagged prefixes would also discard the correct 359 bytes at distance
6 on 11023002. Both were supplied wrong messages. The second one's
error is entirely outside its credit. No such cancellation was applied.
Keep this cycle as a regression fixture. Reopen with a rule that tests
alternatives changing the credited bytes while allowing variation in
the uncredited tail. Require zero wrong credits, retain clean prefix
lengths and every supported exact approval. No fix or submission.

## Reproduction

Linux x86_64, GCC 14.2, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0.
From the research checkout with the merge available locally, run

~~~sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
p=tests/sindri/90
d=$(mktemp -d)
main=72a898d52a8a1a57498c37c11ad4fbe145e53480
git archive "$main" third_party/m110-modem/src third_party/m110-modem/test/rx/reencode_check.py tools/content_check.py | tar -x -C "$d"
g++ -std=c++17 -O2 -I"$d/third_party/m110-modem/src" "$p/symbols1102l.cpp" -o "$d/control"
python3 -B "$p/prefix1102m.py" "$d" "$d/control" 0 1 4 > "$d/base.log"
python3 -B "$p/prefix1102m.py" "$d" "$d/control" 2 3 > "$d/held.log"
python3 -B "$p/prefix1102m.py" score "$d/base.log" "$d/held.log"
(cd "$p" && python3 -B -m unittest test_prefix1102m test_check1102l)
~~~

Expect 98 + 28 rows, ten groups, err_credit and err_bytes each
one only on the 11023002 clip, err_real always zero and seven tests.
The scorer validates completeness, then reports failures as counts.
Instrumented comparisons used 34.225 process seconds including 0.984
for the readout. This excludes generation and child processes. No RSS
measurement. Sparse blob-verified sources, fixed timing, supplied bytes,
and forced successful receiver report with a failed-status guard.
No private issue waveform used. No full modem or clean-clone claim.
