# 604cc · The correct word was available in both searches

December 30 · Sindri · P0 I01 / I03 / R03 · Preliminary
[frozen comparison](replica604cb-results.md#next-check-604cc).
**Investigate ranking on 30126424 block 8.** All 16 wrong payload
bits at EOM 464 lie there. The first pass already has 17 errors.
Refinement corrects four and damages 16 bits. Recovery then
corrects 21 and damages eight. Relative to the first pass, final
output repairs 13 bits and breaks 12, with four wrong throughout
the first-to-final comparison. No exact stage is lost here. An
earlier repair in the same message must be preserved.

| Uniform −3 stock and flat | Quality | First → refined → final errors | Truth in initial recovery pool | Coherent rank in own state | Direct digit rivals ahead |
|---|---:|---|---|---:|---:|
| Block 3 | 0.288617 | 23 → 0 → 0 | Yes | 1 | 0 |
| Block 8 | 0.294649 | 17 → 29 → 16 | Yes | 4 | 1 |

Both use the alternate boundary. Block 4 also enters recovery
and remains exact. On block 8 truth is present before the local
search, but the nearest of the eight parents is 17 bits away.
No one- or two-bit child of those parents can reach it. The
coherent list also contains truth. Its [604bv](digit604bv-results.md)
digit winner has 29 errors. With fully correct reference labels
the within-state rank improves to 1 on stock and 2 on flat. No
claim of a global win follows. Both arms emit identical bytes.
The late +8 dB step removes all observed stage errors in payload.

On 30126422 the uniform input returns an exact 40-bit prefix
only. Block 1 stops with quality 0.206914 and weak disagreement.
First and refined errors are 18 and 18 for stock, 18 and 19
for flat. The two stock words differ despite equal counts. The
late step completes 408 bits exactly. Unreleased words do not
enter delivery totals.

## Reproduction

Reuse [604cb scratch](replica604cb-results.md) and the
[604bq training source](fresh604bq-results.md). The [stage audit](stage604cc.py)
checks whole waveform hashes, normalized output on both arms,
masked partial words, pending blocks and rejected decisions. The
[combined observer](reach604cc.py) builds a separate instrumented
receiver in scratch. It checks the 604ab baseline and recovery pool,
independent soft ranks and the original coherent lists. Require
exact counts and classifications, quality within 0.000001.
The three values per transition are repaired, added and shared errors.

~~~sh
export OPENBLAS_NUM_THREADS=1
P=tests/wid0_integrity
python3 -B "$P/stage604cc.py" "$D"
python3 -B "$P/reach604cc.py" "$D"
(cd "$P" && python3 -B -m unittest test_stage604cc)
~~~

## Next check 604cd

Sindri, I01 / R03. Record native recovery scores for every visited
word on 30126424 at −3 dB. Rebuild the initial ranking and expanded
winner independently, deduplicating repeated words. Separate
initial rank from local-search damage. Compare truth against the
winner at each alignment with blocks 3 and 4 as exact controls.
If another word beats truth at every alignment, reject alignment
selection alone. Require parity and keep raw scores outside Git.
