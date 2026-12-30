# 604fi · Clock history and the current rate interact

December 30 · Sindri · P0 I01 / R05 · preliminary synthetic diagnostic

[Plan](fields604fh-results.md#next-check-604fi) · [Clock probe](clock604fi.py)
· [Gate and prefix tests](test_paths604fi.py) · [Previous exchange](state604fg-results.md)

**On 4805360 a rate change at word 9 can turn a protected stop
into a wrong 424-bit delivery.** Both the rate before that word
and the rate from that word onward matter. Preserve the weak gate.

## Fixed nominal position

Call the original fit L (+68.614 ppm) and the quiet fit H
(+138.224 ppm). Compare all four combinations within each history.
Pivot the earlier fit at word 9 and switch the later rate just
before the first correlation of that word. The nominal sample
there is unchanged to 1e−9 sample. Each matched early pair has
identical first nine traces and all 49 word-entry state scalars
including residual timing. Keep frequency native to each input.

| Through word 8 | From word 9 | Quality | Word 9 first → final errors | Delivery |
|---|---|---:|---:|---|
| L | L | 0.287239–0.287240 | 15 → 0 | exact 424 |
| L | H | 0.279374–0.279375 | 17 → 0 | exact 424 |
| H | L | 0.277305 | 22 → 23 | 424 with 23 wrong bits |
| H | H | 0.239278 | 19 → 18 | first 360 correct, no EOM |

The two histories agree on these discrete outcomes. They share
a seed and suffix. The H → L change lifts quality above 0.25
without repairing the word. The receiver reaches the true EOM.
The L → H change alone does not induce the stop. Reject the
hypothesis that late sampling slope alone explains the original
flip. Only the late slope changes between rows
at fixed early rate. The symbol limit remains from the initial fit.
Both limits allow all 12 signal words.

## Recovery check and frequency control

[The decoder](../../third_party/m110-modem/src/m110d/appd_walsh.h)
can remeasure the path delay using preamble samples with the
modified fit. Quality in [0.25, 0.32) is only one condition.
The alternate Walsh set must also win. On word 9 it loses in
every arm. No path delay has yet been measured. The original
rate and frequency exchanges, self replay and the word 9 pivot
invoke no recovery on any word. The start positions for the two
native histories differ by 0.194328 sample. At the payload anchor,
the fitted rate exchange changes residual timing at word 9 by
about 2.879 samples in the opposite direction to the 3.208-sample
nominal displacement. At the word 9 pivot the residual difference
is about 0.329 sample. Timing tracking absorbs much of the shift.

The frequency-only comparison includes compensation of the complex
gain at payload start. It covers the observed 0.380 Hz difference.
No conclusion about arbitrary frequency errors follows.

## Known simulator clock

Set the post-acquisition rate to the channel's +20 ppm at the
payload anchor while keeping the other acquired parameters.
This is privileged information and only a diagnostic. Quality
0.265697–0.265698 clears the weak gate. First-pass 25 errors
become 13 on word 9. Recovery is entered only at word 10.
The delay estimate there is zero, so no recovery overwrite runs.
Both inputs reach the correct end with all 13 wrong bits in word 9.
The native original delivered exactly. Quiet A originally stopped.
Reject assuming that a more accurate clock alone ensures a safer
decode. No receiver change or operational regression is established.

## Reproduce

Use the [604fa environment](trace604fa-results.md#reproduce).
From tests/wid0_integrity compare discrete results exactly and
quality and displayed times within 0.000002. The two histories
are paired diagnostics, not independent gains or losses.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B clock604fi.py
python3 -B -m unittest test_paths604fi
~~~

## Next check 604fj

Sindri · P0 I01 / R05. Check natural exposure to rate substitution
on a disjoint set of four original receiver inputs. Choose one
previously unnamed exact and one wrong example per generator
order, all with at least ten payload words. Exclude pilot and
shared inputs. Verify each native payload and endpoint against
the frozen archive. Keep samples, acquisition and frequency fixed,
substitute the simulator clock only at the payload anchor and
count paired new wrongs, exact losses, changed wrongs and gains.
Require no exact loss and no new wrong. Stop short of any rate
recommendation. The simulator value is unavailable to a receiver.
