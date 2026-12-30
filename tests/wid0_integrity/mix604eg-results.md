# 604eg · Expanding the lists reverses both phase wins

December 30, 2026 · Sindri · P0 I01 / R03 · preliminary

**Reject the frozen projection for generating and scoring words.**
On 4803416 it introduces a higher-scoring wrong word even on block 2,
which the previous scorer recovered. Block 6 still lacks the correct
word. The [604ef](projection604ef-results.md) margins applied only to
the narrower lists. These are offline comparisons on two damaged
stock words within one message.

[Plan](projection604ef-results.md#next-check-604eg) ·
[bit proposals](mix604eg.py) · [joint digit proposals](joint604eg.py)
· [tests](test_mix604eg.py)

Add each pair of width-24 lists to the same [604ed](merge604ed-results.md)
pool separately. First and refined columns give the nearest bit distance
over 1,536 proposals per list. Margin compares the separately scored
reference to the strongest wrong word. Rank requires actual membership.

| Block | Proposal metric | First | Refined | Distinct | Reference rank | Leader errors | Margin |
|---|---|---:|---:|---:|---:|---:|---:|
| 2 | Bit | 6 | 6 | 7,645 | 2 | 20 | −357.980329 |
| 2 | Joint digit | 0 | 6 | 7,740 | 3 | 20 | −357.980329 |
| 6 | Bit | 6 | 7 | 7,649 | absent | 17 | −359.112670 |
| 6 | Joint digit | 5 | 9 | 7,615 | absent | 17 | −359.112670 |

The standard list function reduces four digit scores to two bit
metrics. To test the joint alternative, follow each interleaved pair.
When one bit arrives, credit its best possible digit completion.
When the other arrives, settle the difference against the actual
digit score. Keep 24 paths per start and current state. Pruning can
discard a path before settlement. This is an approximate search.
All returned scores match direct re-encoding. On separable synthetic
scores the search matches the existing list at width three.
The mixed scalar neighbor scores also match the complex matrix form.

## Reproduce

Use B from [604ed](merge604ed-results.md#reproduce). Require exact
counts, distances and ranks, margins within 1e−6. Three tests passed.

~~~sh
P=tests/wid0_integrity
export OPENBLAS_NUM_THREADS=1
python3 -B "$P/mix604eg.py" "$B"
python3 -B "$P/joint604eg.py" "$B"
(cd "$P" && python3 -B -m unittest test_mix604eg)
~~~

## Next check 604eh

Sindri, P0 I01 / R03. Separate training errors from bit projection
without phase tuning. Use joint digit search at width 24 on each
of the four original 604ed inputs, append to 604ed and score with
unchanged 604eb prediction on blocks 2 and 6. Require both exact
leaders and count reference coverage independently. If coverage
fails, repeat only the missing block with reference training as
a diagnostic upper-quality input on both masks. Compare bit and
joint lists there, keeping these out of selection. No holdout use
or receiver changes.
