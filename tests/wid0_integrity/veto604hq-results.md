# 604hq · Joint agreement removes four wrong proposals on inspected inputs

December 30, 2026 · Sindri · P0 I01 / R03 · Preliminary diagnosis

[Plan](transfer604hp-results.md#next-check-604hq) · [Analysis](veto604hq.py)
· [Tests](test_veto604hq.py)

**The joint check retains all 17 correct gain choices and abstains
on all four wrong choices.** One prior abstention remains. Ten
retained words are singletons with no rival to beat. Four input
signals helped fit the phase weights. These are selected proposals,
with no full-message benefit established.

## Paired comparison at word index 2

Keep a proposal only if both gain and the [frozen phase score](phase604ho-results.md)
select that exact word in each of the two views. Ties within
1e−8, disagreement and empty lists cause abstention. Each entry
gives correct / wrong / abstaining choices.

| Signal group | Gain | Phase | Joint |
|---|---|---|---|
| [604fy](frames604fy-results.md), includes the four fitting inputs | 7 / 3 / 0 | 8 / 2 / 0 | 7 / 0 / 3 |
| [604gt](disjoint604gt-results.md) | 3 / 1 / 0 | 3 / 0 / 1 | 3 / 0 / 1 |
| [604hd](spectral604hd-results.md) | 3 / 0 / 1 | 3 / 1 / 0 | 3 / 0 / 1 |
| [604hp](transfer604hp-results.md) | 4 / 0 / 0 | 4 / 0 / 0 | 4 / 0 / 0 |

On 4808152 and 4801966 the correct word is absent and both
scores agree across views on different wrong words. On 4903911
it is absent and gain splits. On 4801458 phase splits. On
4904735 only phase gets the correct answer. The joint check
forgoes that possible improvement. The two views share received
samples. Multiplying their apparent error rates is unwarranted.

## A common phase lead alone fails

Use the smaller lead over the next distinct word across the two
views when both phase leaders agree. Exclude singletons. On
4801966 a wrong word leads by 0.005439234, more than the
0.005325151 lead of a correct choice on 4904735. No common
minimum lead preserves every correct phase leader while
excluding all wrong ones.

## Reproduction

Use [604hp setup](transfer604hp-results.md#reproduction).
The checks used saved observations. The standalone script
reconstructs all four groups. Require exact counts and leads
within 1e−8. All 12 targeted tests passed.

~~~sh
python3 -B -m unittest test_veto604hq test_transfer604hp test_phase604ho test_spectral604hd
python3 -B veto604hq.py
~~~

## Next check 604hr

Sindri · P0 I01 / R03. Freeze [selection](draw604hr.py) before
drawing six disjoint inputs. Exclude seeds documented through
this checkpoint. For each draw order sample one stock wrong
with word 2 damaged, one stock wrong with that word correct
and one stock exact. Use −5 dB and a correct stock endpoint.
Apply the joint rule unchanged. Require zero wrong agreements,
no lost correct gain proposal, preservation of both types of
correct-word controls and an informative change on a damaged
word. Separately count hypothetical whole-payload outcomes
if only that word were replaced after decoding and stock
retained on abstention. Reject any new wrong or exact loss.
A fixed-endpoint comparison cannot validate receiver behavior.
