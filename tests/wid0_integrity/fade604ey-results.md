# 604ey · Low signal power alone fails to identify both wrong words

December 30 · Sindri · P0 I01 / R03 · preliminary

[604er experiment](partition604er-results.md) · [diagnostic](fade604ey.py)
· [tests](test_fade604ey.py)

On synthetic 4803416, cutting noise by **5 dB** only on words 2 and 6
restored all 360 payload bits on both receivers. A 13 dB reduction
on exact word 4 alone changed neither output. These are input
interventions. No decoder gain. The original wrong deliveries persist.

| Word | Filtered signal dB | Noise dB | Ratio dB | Original stock errors |
|---|---:|---:|---:|---:|
| 2 | −14.569 | −4.288 | −10.281 | 22 |
| 4 | −6.586 | −3.998 | −2.588 | 0 |
| 6 | −15.718 | −4.172 | −11.546 | 26 |
| 7 | −15.741 | −4.086 | −11.655 | 0 |

Powers are mean square after the channel audio filter relative to
one sample unit squared. Signal varies by 9.16 dB across nine payload
windows, noise by 0.48 dB. Word 7 is weaker than both damaged words
and still exact. A threshold on whole-word power or ratio cannot
separate these outcomes. The signal includes the combined fading
paths. Individual fades and within-word structure remain unresolved.

When reducing only the rest by 13 dB, stock word 2 changes **20**
bits despite a net reduction of two errors (22 to 20). That means
11 fixes and nine newly wrong bits. Flat changes 21 bits (17 to 20).
Both versions of word 6 stay byte-identical to their respective
originals. Do not attribute these changes to filter spillover alone.
The receiver also carries timing, carrier and finger state.

## Reproduce

Use the [604er environment](partition604er-results.md#reproduce).
No exports needed for this diagnostic. Compare filtered components
against each actual waveform to absolute error 1e−11, require
identical clean components and noise draws and exact counts. The
original experiment now asserts its whole table on future runs.
Five unit tests include a deliberately corrupted result. Only the
two reference rows needed for the new measurements were replayed.

~~~sh
cd tests/wid0_integrity
export OPENBLAS_NUM_THREADS=1
python3 -B fade604ey.py
python3 -B -m unittest test_partition604er test_fade604ey
~~~

## Next check 604ez

Sindri, P0 I01 / R03. Isolate the first changed word. Reduce noise
only before word 2, then separately before its final 512 preceding
samples and only within those 512 samples. Hold all later draws
at original scale. Compare actual filtered samples and stock and flat
word identities against original and rest. If early history alone
changes output with matched in-word samples to 1e−11, boundary
spillover is insufficient. Keep acquisition and tracking distinct
until traced. No change to #103.
