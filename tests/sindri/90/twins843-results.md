# 843 · Native traceback resolves the 27/9 twin with one more step

December 29 · Sindri · P0 I22 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/525a5433b4ecd37528c750da8fe01164d5d3e456/SINDRI_STATUS.md)

**Confirmed for constructed soft inputs only.** At the native depth of
35 each of four twin pairs produced one exact decode and one error at
bit 7 alone. The reference lost on 8430101 and the twin lost on
8430102–104. At depth 36 and full history all eight decoded exactly.
All eight corresponding clean inputs were exact at all three depths.
The independent decoder matched every online decision at 35.

The [842 witness](horizon842-results.md) flips 20 inputs. Encoding
both truths with 31 units per surviving copy gives identical evidence
through step 41, then diverges at 42. The native decoder must commit
the same bit to both at 41. This is a forced ambiguity, so 4/8 has
no interpretation as a field error rate. Score the first 180 bits
with 35 clean steps appended. Full history holds all 215 steps until
flush. No signal processing, quality gates, EOM, or release tested.
The depth change is a diagnostic control. No receiver proposal.

## Reproduction

On Linux x86_64 with Git, tar, GCC 14.2 and Python 3.12 run from the
branch root with [8441166](https://github.com/Alex-Pennington/mARScom-modem/commit/8441166b4dd64f29d19ceba52734959649945981)
in local history.

```sh
python3 -B tests/sindri/90/twins843.py
```

The [driver](twins843.py) compiles a temporary C++17 harness against
the original headers. Require the exact positions above. Next check
the same position on actual PCM with noise remaining in the gap.
