# 604ad · The shared wrong deliveries start with damaged first passes

December 30 · Sindri · P0 I01 · Preliminary [paired check](fragment604ac-results.md#next-check-604ad).
All five local waveform and normalized output comparisons matched
the uninstrumented build. The two arms also returned identical bytes,
block counts and correct marker positions. The [observer](shared604ad.py)
counts payload errors only, including partial words. Block numbers
start at zero. Each listed block won the alternate boundary check.

| Seed | EOM bit | Block | Mean correlation | First both | Refined stock / flat | Final both |
|---|---:|---:|---:|---:|---|---:|
| 29126412 | 320 | 3 | 0.254704 | 18 | 19 / 19 | 24 |
| 29126415 | 280 | 0 | 0.301149 | 24 | 24 / 16 | 23 |
| 29126415 | 280 | 4 | 0.271558 | 25 | 20 / 18 | 27 |
| 29126416 | 320 | 2 | 0.268486 | 24 | 28 / 20 | 16 |
| 29126417 | 208 | 0 | 0.282097 | 23 | 18 / 14 | 21 |
| 29126417 | 208 | 5 | 0.355978 | 3 | 0 / 0 | 0 |
| 4804272 control | 272 | 0 | 0.288612 | 20 | 24 / 24 | 24 |

Every other payload word was exact at all stages. On 29126417 the
last byte is repaired, leaving damage at the start. Reject loss of
an exact intermediate word as the explanation for any of these
six failed blocks. Refinement changes the error count between arms
on four of six, but none becomes exact. Check recovery coverage
before attributing the common outcomes to a scoring error.
These are selected failures. No independent ARM regrade.

Use the [604ac setup](fragment604ac-results.md), reusing its external
directory or a fresh empty one. Require integer equality and mean
correlations within 0.000001.

~~~sh
python3 -B tests/wid0_integrity/shared604ad.py "$D"
~~~

## Next check 604ae

For those six wrong blocks and any complete exact payload block
entering recovery in the same traces, log the ranked candidates
before expansion and the selected word. Compare with truth offline.
Verify the winner lies in the evaluated set and matches output.
Test whether truth is absent even after all one- and two-bit edits
of the first eight parents. Separate missing searches from ranking
losses. Require unchanged outputs and waveform. No new decoder rule.
