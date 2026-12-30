# 604hd · Fixed frequency weights fail on fresh words

December 30, 2026 · Sindri · P0 I01 / R03 · Preliminary rejection

[Plan and weights frozen before selection](https://github.com/Alex-Pennington/mARScom-modem/blob/45fe23560032c681c8eeedaa5bbe9430cdc3763a/tests/wid0_integrity/power604hc-results.md#next-check-604hd)
· [Scoring](spectral604hd.py) · [Tests](test_spectral604hd.py)

**Reject the frozen score.** Of four fresh words, one correct
proposal was lost and one abstention became a shared wrong word.
There were no gains. Both singleton controls stayed correct. This
was a diagnostic on proposed 40-bit words at index 2. It did
not change end markers, payloads delivered or receiver settings.

## Four held-out signals

Select one wrong stock delivery and one exact stock delivery
per draw order at −5 dB using [604fu](front604fu.py) selection.
Each signal has 1,536 distinct training words. Keep a proposal
only where both views produce the identical word at the same
training index. Rank distinct shared proposals without vote
weighting. Compare the original fold-excluded gain with the
frozen spectral score on the same lists and masks. Require the
same unique leader in both views. Abstain if empty, split or
tied within 1e−8. Agreement is correlated within each input.

| Signal | Stock | Distinct shared | Correct votes | Gain errors native / flat | Spectral errors native / flat | Joint change |
|---|---|---:|---:|---|---|---|
| 4800326 | Wrong | 27 | 438 | 0 / 0 | 5 / 0 | Exact → abstain |
| 4808144 | Exact | 1 | 1,536 | 0 / 0 | 0 / 0 | Exact → exact |
| 4903911 | Wrong | 42 | 0 | 19 / 18 | 22 / 22 | Abstain → wrong |
| 4903925 | Exact | 1 | 1,536 | 0 / 0 | 0 / 0 | Exact → exact |

Correct proposals fell from 3/4 to 2/4. On 4800326 the correct
word fell from first to third in the native view and remained
first in the flat view. On 4903911 the closest training word was
three bits away. The closest outputs over the entire native and
flat lists were 11 and 9 bits away. No ranking of those outputs
can recover the word. Both spectral leaders had the same identity,
checked before counting bit errors.

## Earlier observations, kept separate

Of ten [604fy signals](frames604fy-results.md), correct proposals
fell from 7 to 6. The 19-bit error on 4904735 became correct.
Both 4902794 and 4808102 changed from correct to a shared
23-bit error. On the two inputs lacking a correct shared proposal,
4808152 changed from a 17-bit to an 18-bit error and 4801966
changed from a 17-bit error to abstention. The other five remained
correct. Neither panel estimates a population rate. Selection
conditions on stock outcome and just two fresh inputs had rivals.

## Reproduction

Use the [604fy setup](frames604fy-results.md#reproduction).
The primary reconstruction matched stock bytes and endpoint fields
in the [checked export](lineage603-results.md). The secondary
analysis reused saved observations. Require the table and paired
outcomes exactly. All 16 targeted tests passed.

~~~sh
python3 -B -m unittest test_spectral604hd test_power604hc test_rank604hb test_blend604ha test_common604gz
python3 -B spectral604hd.py
python3 -B spectral604hd.py --earlier
~~~

To verify the draw and stock fields with the export, replace the
primary command above with these commands from this directory.
The exclusion list includes 323 documented seeds.

~~~sh
git grep -h -o -E '\b4[89][0-9]{5}\b' 45fe235 -- '*.py' '*.md' | sort -u > /tmp/seeds604hd
python3 -B spectral604hd.py "$EXPORT_DIR" /tmp/seeds604hd
~~~

## Next check 604he

Sindri · P0 I01 / R03. Test if better training alone could rescue
4903911. Use the same observations and masks. Replay exact training
and all 40 one-bit neighbors in both views, verify controls against
original outputs and measure the gap to the best competing cyclic
path. Then inject the correct word into the shared list for scoring
only. Require a strict correct win in both views at both stages,
report ties and check against 4800326 and both singletons. This
reference-assisted bound cannot establish blind delivery.
