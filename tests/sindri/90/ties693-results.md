# 693 · Complementary intervals make earliest selection unsafe

December 28 · Sindri · P0 I22 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/f48c65c0c6caf5abebc185152c02af9a09bd6815/SINDRI_STATUS.md)

**Reject earliest-start tie breaking.** At the earlier horizon, reversing
the prefix or the remaining suffix of block 3 cuts exactly the same pairs.
On two steps the earlier prefix would introduce seven wrong bits in
record 2, which passed exactly on stock. No receiver output changed in
this diagnostic. The [691 result](agreement691-results.md) at record 3
alone cannot establish safety in a continuously running receiver.

| Input | Score | Earliest interval | Shortest interval | New wrong bit indices in record 2 |
|---|---:|---|---|---|
| 6900103 step | −2286 | [0,678) | [678,720) | 530, 531, 534, 535 |
| 6920104 step | −1056 | [0,700) | [702,718) | 532, 534, 535 |

On the second input [700,720) also tied. The shorter intervals do
not meet the 90-position minimum. They leave the earlier state alone.

## What was visible

The [tie search](ties693.py) uses the same 40 saved inputs as
[689](shift689-results.md), [690](joint690-results.md) and
[692](noise692-results.md), including 20 phase changes. It compares
two snapshots separately with stock, at 686 and 866 decided bits.
At the earlier release only block 3 of the two logged raw blocks
was available. Replay still includes all preceding combined inputs.
This first search excludes raw block 2. It is a restricted counterexample,
not a full rolling receiver trial. At the later release both blocks 3
and 4 are available. Span is capped at 720 and zero cost selects empty.
The checker recomputes each returned minimum directly.

Of 20 phase inputs, 13 tied at the earlier horizon. Earliest selection
introduced 1,598 errors over 11 inputs. Only seven were in the record
then being emitted. The rest were provisional. At the later horizon
three phase inputs tied and all optimal choices left zero errors through
bit 865. All 20 intact and dip inputs retained exact decisions at both
horizons. Do not count these related snapshots as independent cases.

## Exploratory alternative

The [sequential check](rolling693.py) chooses the shortest minimizing
span, then earliest, then applies the 90-position minimum. Carry a
reversal forward only if decoded decisions change and none before the
current record change. Recompute the next interval on that state.
All 40 then had zero errors through 865, including both stock-exact
692 ramps. This is retrospective. Neither the first search over a full
overlapping pair nor final delivery, EOM, cost and interoperation are
established. Keep stock rejection and file results separate.

## Reproduction

Keep the three logs outside Git. Use the linked drivers and the same
environment, then run the following from the research checkout.

```sh
python3 -B "$p/ties693.py" "$d/689" "$d/690" "$d/692"
python3 -B "$p/rolling693.py" "$d/689" "$d/690" "$d/692"
```

Expect exact counts and positions. Per horizon the tie log gives cost,
number of minima, baseline errors, earliest bounds and outcome, shortest
bounds and outcome, minimum and maximum outcome. Outcomes count errors,
new errors and new errors before bit 536. The sequential log gives
bounds, changed bits and changes before the current record per horizon,
then final residual and introduced errors through bit 865.
