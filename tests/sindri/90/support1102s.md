# 1102s · What stops a correct 1200S claim at 89 or 269 bytes?

December 31 · Sindri · I28 / R34 · [#99](https://github.com/Alex-Pennington/mARScom-modem/issues/99) and
[#102](https://github.com/Alex-Pennington/mARScom-modem/issues/102). Second and final diagnostic cycle on
the two true [1102r partials](qpsk1102r.md#decision). Independent of
the supplied 600S failures in [1102o](edge1102o.md). No decoder or
default changes. Keep natural receiver evidence separate.

## Frozen before collection

Use [#103](https://github.com/Alex-Pennington/mARScom-modem/commit/72a898d52a8a1a57498c37c11ad4fbe145e53480), 1102r's unmarked four-block
generator, transmitter, timing, 360-byte payload, per-signal true
twin, complex noise and both parser settings. Only two earlier true
partials and the correct and incorrect 11030012 twins are retained.
Check stock reproduction before interpreting them. Exclude them from
fresh counts. Never feed expected bytes or error positions to a rule.

**Hypothesis.** Including the preceding D1/D2 symbols as ordinary
probes reduces one-byte detection power at a later block's first
frame. For each block measure the fit test, far-off counts, first
frame separation and one-byte power before and after resetting
only that soft estimate to the current probes at each block start
as in 1102o. Check that the remaining frames, hard decisions, last
bits test, true waveform and claim are identical. Record the
strongest coded alternative even on true partials to distinguish
local contradictory evidence from lack of power. Require the first
unsupported block to clear and the whole claim to pass. A better
first-frame estimate alone fails.

Use 1102r with the QPSK veto as baseline and the reset plus the same
veto as trial. Retain stock wrong verdicts. Do not grant partial
extensions. Keep the stock result for every changed refusal. Stop
on any newly wrong approval, improper partial credit, true loss or
failed receiver promotion. Require zero false approvals remaining,
retention of the 11030012 veto, and a true whole recovery in both
the retained and held-out groups. No threshold adjustment. If
unsuccessful, park the two retained failures until independent
evidence predicts a change in whole decisions.

## Disjoint controls

| Group | 8 dB | 9 dB | Clean |
| --- | --- | --- | --- |
| Initial | 11032000–03 | 11032004 | 11032005 |
| Held out | 11032010–13 | 11032014 | 11032015 |

Score each fresh waveform in both arms in alternating order on the
true claim and the following individual alterations. Block and bit
indices start at zero. Check each changed constellation point against
C++. Include a first-block control and a fully visible change.

| Block | Changed bits | Purpose |
| ---: | --- | --- |
| 0 | 384 | No preceding block |
| 1 | 384 | Two changes at the first frame |
| 3 | 413 | Minimum visible single |
| 3 | 0 | Full single |
| 3 | 27 and 28 | Adjacent pair |
| 1 | 29 and 32 | Spaced pair |
| 3 | 413 and 416 | Spaced pair sharing the prior single location |

**Distinct check for the #109 gap.** The single-bit veto does not
directly search two-bit events. Independently assess if it misses
any supplied two-bit error with seven visible bit changes. In shadow
mode test all pairs one to six bits apart that remerge in the same
block and have that minimum support. Combine masks by XOR before
scoring. Use the same clipped likelihood rule and the same 1102r
cutoff for this smaller added family. Record false approvals
prevented, new wrongs, true losses and CPU separately against the
unchanged 1102r baseline. Require a fresh held-out prevention,
clean and true controls retained and zero unsupported credits or
false approvals remaining. Do not infer efficacy without a
baseline failure. The shadow test cannot release bytes.

Keep the groups separate, count independent waveforms rather than
claims and require all scheduled observations for any positive
decision. No cluster rerun or promotion on descriptive evidence.

## Decision

**Reject the first-frame reset for these cases.** The [frozen
comparison](https://github.com/Alex-Pennington/mARScom-modem/blob/1e0761214f877699c49321a689bd3dffc0fd91a9/tests/sindri/90/support1102s.md)
matched all four retained waveform digests and verdicts. Both true
partials passed data fit and the last bits check, with zero far
probes and zero far data in the affected block. Two far changes
would be needed. Detection power stayed below the stock 0.99 gate.

| Seed | Block | Credit | First separation before → after | Power before → after | Upper bound |
| --- | ---: | ---: | ---: | ---: | ---: |
| 11030000 | 1 | 89 | 2.175 → 15.693 | .981135 → .985515 | .988070 |
| 11030013 | 3 | 269 | 1.906 → 15.573 | .980874 → .985251 | .987893 |

The [power test](https://github.com/Alex-Pennington/mARScom-modem/blob/72a898d52a8a1a57498c37c11ad4fbe145e53480/third_party/m110-modem/test/rx/reencode_check.py#L610)
uses a binomial tail for at least two hits in ten trials. Invert
that function at the measured powers to obtain the mean per-frame
probabilities .464125 and .463212. Even adding 1/34 to each mean
overstates any possible increase from replacing one frame. Reapplying
the same tail gives the upper bounds above, rounded upward. No
smaller far-probe count is possible and the hard gap is unchanged.
The strongest single competitors scored −55.527 and −46.729. There
is no evidence here of a competing single event winning. The reset
changed no raw decision in the fresh groups either. Park both
retained partials. Reopen only with independent multi-frame support
that predicts a whole-message improvement without relaxing a gate.

**Preliminary pass for the separate two-bit veto.** On held-out
11032014, 9 dB, block 3, bits 27 and 28, the supplied wrong claim
earned 360 bytes from both stock and 1102r. The strongest single
scored −11.872. The paired competitor scored +59.851 for the
injected change against a frozen cutoff of 20.961. Credit fell to
zero. The strongest pair on its correct twin scored −54.525.
No message was recovered. The retained 11030012 single-bit veto
held. This is a residual false approval shared with stock.

| Fresh approvals | Initial baseline → added veto | Held-out baseline → added veto |
| --- | ---: | ---: |
| True | 4 → 4 / 6 | 6 → 6 / 6 |
| Single alteration | 0 → 0 / 24 | 0 → 0 / 24 |
| Two alterations | 0 → 0 / 18 | 1 → 0 / 18 |

All 96 fresh decisions completed. Zero new wrong, wrong partial or
exact loss. The 8 dB truths 11032000 and 11032002 stayed unverified
at zero bytes. Their block 0 power was .98184 and .98457 with no
prior D1/D2 frame. Keep this general power question open separately.
All 36 two-bit competitors located the supplied event in diagnostics,
but 35 were already rejected. Only one of 12 independent fresh signals
changed (two-sided exact sign p = 1). Zero losses on ten approved true
controls gives a common-rate exact two-sided 95% upper bound of 30.8%.
No natural decoder, fading, live, throughput or sensitivity inference.

Fresh process CPU 8.424 s for the baseline, 8.163 s for the reset arm,
and 0.038 s additional for the two-bit decision on the baseline path
(8.463 s total). Excludes generation, child processes and extra
diagnostics on refusals. Peak shared RSS 117,960 KiB. No production
change. [Runner](support1102s.py) and [scalar port](pair1102s.py)
search 16 of 4,263 possible pairs at gaps one through six per block.
The [tests](test_support1102s.py) compare coordinates and scores on
independent complex fixtures. Other error events remain open.

## Reproduction

Use Linux x86_64, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0 and
GCC 14.2. From a research checkout containing the #103 commit run

~~~sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
p=tests/sindri/90
d=$(mktemp -d)
main=72a898d52a8a1a57498c37c11ad4fbe145e53480
git archive "$main" third_party/m110-modem/src third_party/m110-modem/test/rx/reencode_check.py tools/content_check.py | tar -x -C "$d"
g++ -std=c++17 -O2 -I"$d/third_party/m110-modem/src" "$p/symbols1102r.cpp" -o "$d/control"
for group in 0 1 2
do
  python3 -B "$p/support1102s.py" "$d" "$d/control" "$d" "$group"
done
(cd "$p" && python3 -B -m unittest test_support1102s test_qpsk1102r test_local1102p test_visible1102n test_credit1102q test_edge1102o test_prefix1102m test_check1102l)
~~~

Expect groups of 4, 48 and 48 pairs. Only group 2 has a pair stop.
Do not count printed summaries of earlier groups twice. Tested with
sparse blob-verified inputs. No fresh-clone or full-suite claim.

## ARM64 scope

Sindri owns one Pi component validation on 32 independent perfectly
equalized QPSK draws 11033000–31, even at 8 and odd at 9 dB. Clean
smoke 11033032 separate. Condition on prior approval before the
1102r single check. Compare that single check with single plus pair
on true labels and each of the three frozen two-bit changes in all
four blocks. Include bit 413 in block 3 and a prior refusal. Require
all true approvals, zero remaining false approvals, no released
refusals, actual two-bit stops in both levels, successful smoke and
full coverage. No field or decoder inference. Separate from #109.
