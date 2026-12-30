# 604cn · Three missing words would survive a changed search

December 30, 2026 · Sindri · P0 I01 / R03 · preliminary

**Coverage matters on three of five wrong blocks.** Giving the
correct word to the ranking calculation after decoding makes it
win on 29126412/3, 29126415/0 and 29126417/0. It still loses on
29126415/4 and 29126416/2. The first two 29126415 results belong
to one payload. These are reference-assisted comparisons only.
No extra word entered the actual delivery path.

## Paired check

[Observer](parent604cn.py) verifies waveform hash and native results
against 604ab. After the native winner is fixed, score the transmitted
word and every one- and two-bit edit. Check all original scores on
repeated visits, the order of the 1,537 initial entries and the
8 × 820 edit sequence. Reconstruct both searches independently.
Add the transmitted word only when absent. Reselect eight parents
including native duplicates. Exclude edits reachable only from a
displaced parent. The observed inputs to each block stay fixed.
[Design](flanks604cm-results.md#next-check-604cn) and
[original omissions](coverage604ae-results.md).

Margins are truth minus strongest other word in the **original**
visited set and truth minus its best radius-two neighbor. Ranks
include the proposed addition. Both arms agree on these values.

| Seed / block | Rank | Original margin | Neighbor margin | Selected errors before → after |
|---|---:|---:|---:|---:|
| 29126412 / 3 | 1 | +0.000839925 | +0.006081625 | 24 → 0 |
| 29126415 / 0 | 1 | +0.003577640 | +0.007403926 | 23 → 0 |
| 29126415 / 4 | 27 | −0.009618525 | +0.001444074 | 27 → 27 |
| 29126416 / 2 | 32 | −0.005247467 | +0.003409467 | 16 → 16 |
| 29126417 / 0 | 1 | +0.001518301 | +0.006048304 | 21 → 0 |
| 30126424 / 3 | 1 | +0.015555866 | +0.015555866 | 0 → 0 |
| 30126424 / 4 | 1 | +0.020827458 | +0.027323706 | 0 → 0 |
| 30126424 / 8 | 40 | −0.005449770 | +0.006399940 | 16 → 16 |

On 29126417 the original margin reproduces [604ci](predict604ci-results.md)
and the changed set contains 8,096 distinct words versus 8,095.
The three 30126424 words were already present. Their search did
not change. All eight transmitted words beat every immediate
neighbor, even where a distant rival wins. A peak within two edits
therefore does not establish overall correctness.

## Reproduce

Use the [604cl environment](local604cl-results.md#reproduce).
No earlier traces are needed. Require the table within 1e−8 for
margins, exact ranks and error counts, and no better local edit.

~~~sh
P=tests/wid0_integrity
D=$(mktemp -d)
python3 -B "$P/kit604ab.py" "$D/baseline"
OPENBLAS_NUM_THREADS=1 python3 -B "$P/parent604cn.py" "$D"
(cd "$P" && python3 -B -m unittest test_parent604cn)
~~~

## Next check 604co

Sindri, I01 / R03. On the five missing words take the first
nearest initial proposal in native order. Evaluate all subsets
of its incorrect bits without feedback into decoding. Does a
strictly score-improving sequence of one- or two-bit corrections
reach the reference? Compare unrestricted best local moves over
all 820 neighbors at the same starting point, up to five steps.
Stop at a local optimum. Require exact endpoints on the three
coverage-limited blocks before considering a way to select starting
words. The nearest start is a diagnostic using known truth. Keep
the other two blocks separate. Record any gap between reachability
and actual ascent and the original start rank.
