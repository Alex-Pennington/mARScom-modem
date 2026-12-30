# 603aw · The earlier word already fails on the first pass

December 29 · Sindri · P0 I20 · Preliminary [paired trace](exposure603av-results.md#next-check-603aw).

**Keep the endpoint lock.** The two unlocked experimental arms both
release a wrong 26-byte message at bit 208 on 4809470. All 22 errors
are in block 4 (zero-based). Blocks 0–3 and the final byte are exact.
The stock fragment has 26 errors in block 4 and stays incomplete.
This reproduces a wrong prediction already counted in #39. The
restricted trial repeats it locally. Neither contributes a new
observation to the pool totals.

| Seed · block | First | Refined | Train first | Train refined | Final stock / prediction / trial | Unlocked prediction and trial |
|---|---:|---:|---:|---:|---|---|
| 4809470 · 4 | 23 | 22 | 22 | 18 | 26 / 22 / 22 | Wrong at 208 |
| 4800183 · 3 | 19 | 0 | 0 | 0 | 0 / 0 / 0 | Incomplete |
| 4900993 · 2 | 0 | 0 | 0 | 0 | 0 / 0 / 0 | Exact at 128 |

Counts are bit errors per preceding 40-bit word. Training uses
the union of fingers with each set of labels separately. On 4809470
the alternate won at symbol 6848 and correlation 0.251211.
No observed variant resolves that word. On 4800183 refinement
removes 19 errors, so first-pass damage alone cannot diagnose
remaining corruption. On all three records no earlier word changed
from truth. On 4906352 all arms failed identification and stayed
incomplete. Exclude it from SHORT comparisons.

The [observer](early603aw.py) replays identical waveform bytes
against the uninstrumented trial and verifies both archived arms
after removing cost fields. Local x86_64 replay uses each originating
draw order. Requiring the stock EOM flag and position keeps all four
incomplete, withholding one exact recovery as well as one wrong
release. Reject independent acceptance on this selected test. No
production change or population estimate.

After [603 setup through order523](lineage603-results.md#reproduction)
build both probes in scratch, or reuse the unchanged 603ak and 603af
builds. Require all assertions and the integer table exactly.

~~~sh
python3 -B - <<'PY'
from marker603ak import Path,build,trace,restrict
build(Path('marker603ak'),trace)
build(Path('restrict603af'),restrict)
PY
python3 -B "$PYTHONPATH/early603aw.py" "$PWD/wid0-exports" marker603ak/probe restrict603af/probe
~~~

## Next check 603ax

On the existing three identified waveforms compare the two union
words to each other and to the refined decision at every complete
pre-marker block. Before inspecting truth, flag a prefix if either
union word differs from refined anywhere. Require a flag on 4809470
block 4, no earlier flags, and none on the two clean prefixes.
If it fails, isolate the first discordant clean block. If it passes,
challenge on disjoint archived wrong and exact deliveries. Keep
4906352 excluded and leave all outputs and endpoint rules unchanged.
