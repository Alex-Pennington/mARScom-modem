# 604gp · Original training can generate the missing word with selected masks

December 30, 2026 · Sindri · P0 I01 / R03 · Preliminary feasibility

[Plan](masks604go-results.md#next-check-604gp) · [Transfer](transfer604gp.py)
· [Tests](test_transfer604gp.py)

**The original list supplied 12 mask and training pairs that
recovered the same correct word in both frames on 4801966.**
The original selection had zero correct words among 1,536
proposals in either frame. This isolates one cause of the
missing word. The training list can support a correct second
pass when the receiver uses different fingers. The nine
masks were chosen with knowledge of truth on this signal.
They supply no blind selection rule or validated delivery gain.

## Same word and observations, changed training

Freeze the first certified mask at each [feasible triple](masks604go-results.md).
All nine reproduce the exact-training control on both frames.
For each substitute the 1,536 original first-pass proposals.
A strict loss to any of the 47 legal original union outputs
excludes truth. Run the full closed-path solver on all other
rows, check against the RAKE replay and require an exact win
under the adverse 1e−5 bit perturbation.

| Sites | Native remaining | Native exact | Flat remaining | Flat exact |
|---|---:|---:|---:|---:|
| 15, 16, 22 | 296 | 0 | 417 | 0 |
| 16, 17, 19 | 208 | 4 | 263 | 4 |
| 16, 17, 22 | 221 | 1 | 363 | 5 |
| 16, 19, 22 | 357 | 5 | 457 | 8 |
| 16, 19, 26 | 92 | 1 | 122 | 1 |
| 16, 22, 26 | 182 | 0 | 281 | 1 |
| 16, 22, 27 | 180 | 0 | 272 | 0 |
| 16, 22, 30 | 137 | 0 | 240 | 3 |
| 16, 22, 34 | 140 | 2 | 199 | 2 |
| Total of 13,824 | 1,813 | 13 | 2,614 | 24 |

The intersection uses the identity of both training and mask.
One native hit and 12 flat hits have no paired hit in the other
frame. Counts represent searches on one word, with unknown
numbers of shared wrong outcomes at this stage.

## Separate control inputs

Add the same offsets by set union with each input's own
selection. Compare full words at proposal indices 0, 384, 768
and 1152. Each row below pools nine masks, four proposals and
nine signals. The two views of a signal share samples.

| Frame | Exact kept | Exact lost | Wrong to exact | Same wrong | Changed wrong |
|---|---:|---:|---:|---:|---:|
| Native | 162 | 0 | 14 | 56 | 92 |
| Flat | 180 | 0 | 8 | 59 | 77 |

All four stock-exact controls retained all 36 correct words
per frame per input. The native gains came from 4808102 (3)
and 4904698 (11), the flat gains from 4808102 (2) and 4904735
(6). Changes between wrong words matter because agreement
can still support a wrong delivery. The controls are separate
from the fitting input but previously examined. The pairs
are dependent, so they cannot estimate a population error rate.

## Reproduction

Use [604fy setup](frames604fy-results.md#reproduction). This
run used saved observations and compared all nine masks to
604go element by element in the original mask
type. Require exact counts. All 19 targeted tests passed.

~~~sh
python3 -B -m unittest test_transfer604gp test_masks604go test_attain604gn test_extent604gm test_third604gl test_force604gk
python3 -B transfer604gp.py
~~~

## Next check 604gq

Sindri · P0 I01 / R03. Use the original C++ closed-path
solver on the stored metrics of 4801966. Verify unedited
words and all hit totals. Count shared wrong words by
identity at matching proposals. For each mask test whether
the truth is the unique undominated agreement on training
count and original held-out gain score in each frame. Also
score using the added fingers to isolate the selection effect.
As a paired control shift each added offset one step around
the ordered 14 noncentral offsets, wrapping at +7, preserving
sites and counts. Compare gains and losses at matching indices.
Reject agreement as sufficient if any shared wrong survives.
No live acceptance changes.
