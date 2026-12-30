# 604gs · Unused fingers favor the wrong word in both frames

December 30, 2026 · Sindri · P0 I01 / R03 · Preliminary rejection

[Plan](subtract604gr-results.md#next-check-604gs) · [Scores](unused604gs.py)
· [Tests](test_unused604gs.py)

**Reject confirmation on unused offsets.** On 4801966 only
(16, 19, 22) retained the truth along with two wrong words.
The best wrong word beat truth by 24.395 native and 195.552
flat in the unused-finger scores. Both picked the same wrong
word. The other eight intersections lacked truth, and both
frames agreed on a wrong winner in each. No delivered messages
were changed.

## Comparison before subtraction

Start from the [unsubtracted intersections](subtract604gr-results.md).
For each mask, exclude every symbol and offset pair used in
the original, selected or shifted arm. On the remaining pairs
compare [gain scores](held604ft.py) after excluding the scored
fold from the gain fit. Require the same sole winner in both
frames. Retain ties within 1e−8 and abstain on disagreement,
ties or empty lists. Adjacent fingers share signal evidence.
A singleton has no challenger and therefore gains no evidence.

| Input and starting set | Correct choice | Wrong choice | Abstain |
|---|---:|---:|---:|
| 4801966 multiple | 0 | 9 | 0 |
| Nine controls multiple | 4 | 5 | 0 |
| Nine controls singleton | 52 | 18 | 0 |
| Nine controls empty | 0 | 0 | 2 |

The four correct resolutions were two each on 4902794 and
4808102. On 4904735 all five ambiguous sets lacked truth.
The four stock-exact inputs had 36 correct singletons.
As in 604gr, control lists use four training indices and the
diagnostic uses all 1,536. These are dependent word choices
on selected inputs. There is no estimate of a field error rate.

## Reproduction

Follow [604fy setup](frames604fy-results.md#reproduction).
The analysis used the saved C++ words from 604gq and 604gr.
The standalone script rebuilds those inputs. Require exact
counts and margins within 0.001. All 443 discovery tests passed.

~~~sh
python3 -B -m unittest test_unused604gs test_subtract604gr test_agreement604gq test_transfer604gp test_masks604go test_attain604gn test_extent604gm test_third604gl test_force604gk
python3 -B unused604gs.py
~~~

## Next check 604gt

Sindri · P0 I01 / R03. Test transfer of proposal coverage
to four disjoint observations using the 604fu selection with
salt 604gt and one case per outcome and draw order. Exclude
all documented seeds through this commit. Freeze (16, 19, 22),
the only mask retaining truth in both edited frontiers. Compare
the original, selected and shifted versions at the same 1,536
blind training indices per input. Count paired exact gains and
losses and new shared wrongs by identity. Require new coverage
of a previously missing correct word, no paired exact losses,
no new wrong agreements and no equivalent recovery by the
shift. These are list checks only. Do not change delivery.
