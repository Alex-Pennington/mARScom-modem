# 604ae · None of the five wrong blocks was in reach of the search

December 30 · Sindri · P0 I01 / R04 · Preliminary [frozen check](shared604ad-results.md#next-check-604ae).
The [observer](coverage604ae.py) captures the ordered 1,537 entries
including refinement and duplicates. The nearest reachable distance
is the smaller of the initial minimum and the top-eight minimum less
two, bounded below by zero. Every one- and two-bit edit of those
eight is evaluated. Distances are to the transmitted 40-bit word,
computed after decoding. Both arms gave these results.

| Seed | Block | Nearest ranked | Nearest top eight | Nearest visited | Selected errors |
|---|---:|---:|---:|---:|---:|
| 29126412 | 3 | 9 | 18 | 9 | 24 |
| 29126415 | 0 | 5 | 17 | 5 | 23 |
| 29126415 | 4 | 9 | 16 | 9 | 27 |
| 29126416 | 2 | 10 | 11 | 9 | 16 |
| 29126417 | 0 | 7 | 15 | 7 | 21 |
| 4804272 control | 0 | No list | — | — | 24 |

**Reject reranking alone for the four shared wrong deliveries.**
No exact word was accessible. No additional complete exact payload
word entered ranked search in these five probes, so specificity is
untested. Each winner was reachable and equal to the emitted word.
Waveforms and normalized records matched the uninstrumented build.
This is local x86_64 mechanism evidence on selected synthetic cases.

4804272 met the quality and boundary conditions but produced no
ranked list. The [archive](lineage603-results.md) also records zero
recovery calls on both arms of ARM batch 0267, row zero. That
comparison uses stock and prediction. Separate missing delay from
an empty search. The [estimator](../../third_party/m110-modem/src/m110d/appd_rx.h)
excludes peaks closer than two chips. At four samples per chip
the simulated 0.5 ms separation is 4.8 samples, inside eight.
That alone does not establish the observed peak or the reason
for bypass. See [related timing limits](path590-results.md).

After [604ad setup](shared604ad-results.md), require exact counts.

~~~sh
python3 -B tests/wid0_integrity/coverage604ae.py "$D"
(cd tests/wid0_integrity && python3 -B -m unittest test_coverage604ae)
~~~

## Next check 604af

On 4804272 hold all else fixed, cross 0.5 and 1 ms delay with
−3 and +8 dB. Observe fixed-section count, peak locations inside
and outside eight samples, relative heights, estimated delay and
actual recovery entry. Test whether a strong inner peak is excluded
on the failed input and an eligible peak appears with greater
separation. Distinguish an uncalled estimator from a zero return.
Verify waveform and output parity. No gate or threshold changes.
