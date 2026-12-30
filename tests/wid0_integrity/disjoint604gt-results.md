# 604gt · Reject fixed three-position transfer on fresh inputs

December 30, 2026 · Sindri · P0 I01 / R03 · Preliminary rejection

[Plan](unused604gs-results.md#next-check-604gt) · [Probe](disjoint604gt.py)
· [Tests](test_disjoint604gt.py) · [Original feasibility](masks604go-results.md)

**The fixed mask gained 227 paired correct agreements and
lost 29, three directly to shared wrong words.** There were
596 new wrong agreements by proposal identity. Neither wrong
input lacked a correct proposal before the edit. The two
stock-exact controls retained every correct proposal. Reject
this transfer as a general rule. These are changes to diagnostic
lists at word index 2, with no change to any delivered payload.

## Four disjoint observations

Freeze the additive example at (16, 19, 22) from 4801966.
Pair each first-pass training proposal across native and flat
phase and then across masks. The shifted arm moves the added
fingers one noncentral slot with wrap as in [604gq](agreement604gq-results.md).
Each input has 1,536 training choices. The two views must
agree on the entire word. The table gives correct agreements
and same-word wrong agreements, in that order.

| Seed | Stock message | Original | Selected | Shifted |
|---|---|---:|---:|---:|
| 4801458 | Wrong | 1 / 995 | 1 / 1,031 | 10 / 803 |
| 4801793 | Exact | 1,536 / 0 | 1,536 / 0 | 1,536 / 0 |
| 4900523 | Wrong | 282 / 155 | 480 / 155 | 93 / 185 |
| 4904566 | Exact | 1,536 / 0 | 1,536 / 0 | 1,536 / 0 |

A new wrong agreement occurs when the edited views agree on a
wrong word and the original pair did not agree on that same
word at that index. Changing between two shared wrong identities
counts as both one new and one removed wrong agreement.

| Seed and arm vs original | Exact gains | Exact losses | Loss to wrong | New wrong | Removed wrong | Changed wrong |
|---|---:|---:|---:|---:|---:|---:|
| 4801458 selected | 1 | 1 | 1 | 490 | 454 | 178 |
| 4801458 shifted | 10 | 1 | 1 | 624 | 816 | 348 |
| 4900523 selected | 226 | 28 | 2 | 106 | 106 | 18 |
| 4900523 shifted | 13 | 202 | 0 | 135 | 105 | 6 |

Both exact controls have zero changes on all these measures.
On 4801458 the sole original correct agreement at zero-based
index 877 became a shared wrong word. The replacement correct
agreement also occurred in the shifted arm. On 4900523 the
unchanged 155 wrong agreements conceal 106 new ones, including
losses at 848 and 1145. Counting distinct wrong identities absent
from the entire original shared list gives 39 on 4801458 and
five on 4900523 for the selected mask.

The observations were selected by outcome at −5 dB. The 6,144
pairs share four signals. No rates or uncertainty estimates
for independent messages follow. There was no missing-word
opportunity here, so that question remains open. The paired
losses independently fail the frozen check.

## Reproduction

Use [604fy setup](frames604fy-results.md#reproduction). Selection
used salt 604gt and excluded 319 documented seeds. The four
reconstructions matched the [checked export](lineage603-results.md)
on stock bytes and endpoint fields. All 12,288 original word
comparisons matched the C++ solver. Require exact counts.

~~~sh
python3 -B -m unittest test_disjoint604gt test_agreement604gq test_transfer604gp
python3 -B disjoint604gt.py
~~~

For selection and archive verification use this form instead
of the final command. Embedded inputs suffice without the export.

~~~sh
git grep -h -o -E '\b4[89][0-9]{5}\b' 7791c8b -- '*.py' '*.md' | sort -u > /tmp/seeds604gt
python3 -B disjoint604gt.py "$EXPORT_DIR" /tmp/seeds604gt
~~~

## Next check 604gu

Sindri · P0 I01 / R03. For the three exact-to-shared-wrong
transitions, hold training and observations fixed and vary all
eight subsets of the three sites. Pair with all 227 joint
gains. Identify the minimal damaging subsets, rival identity
and distance. Require a common nonempty subset that preserves
the three exact words and keeps at least one gain on each
affected input. A pass on this selected subset still requires
all-index controls. No delivery change.
