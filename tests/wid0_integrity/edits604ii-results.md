# 604ii · None of 40 training-bit edits preserves the isolated raw hit

December 30 · Sindri · P0 I01 / R03 · preliminary diagnostic.

**Reject local one-bit training edits as a source of additional
correct proposals at 40126412/8.** The single raw hit identified
in [604if](midpoint604if-results.md) disappears on all 40 edits.
Raw outputs have 13–28 errors. Neither full nor midpoint carrier
compensation restores truth. Both necessary-recovery controls
retain raw access under multiple edits.

## Method

[Plan and anchors](local604ih-results.md#next-check-604ii) ·
[observer](edits604ii.py) · [checks](test_edits604ii.py).
Use the frozen first successful raw training path per word,
identified retrospectively using synthetic truth. Run a diagnostic
on ranks 1 and 7 of state 0 and rank 24 of state 41 in each
observed changed recovery. Flip one transmitted bit at a time
after cyclic alignment, holding observations, timing and finger
selection fixed. Compare only the designated anchor per word.
No substitution, feedback or truth in receiver decisions.

## Evidence

All five unedited anchors yield truth in the raw view. Entries
count edits yielding the exact word out of 40. Paired means full
and raw agree on truth for the same edit. All paired hits here
also match midpoint.

| Seed / word | Unedited exact views | Full | Half | Raw | Paired | Raw errors |
|---|---|---:|---:|---:|---:|---|
| 40126412 / 8 | Raw | 0 | 0 | 0 | 0 | 13–28 |
| 40126433 / 2 | Raw | 13 | 13 | 12 | 11 | 0–28 |
| 40126433 / 5 | Half and raw | 5 | 5 | 4 | 4 | 0–30 |
| 4808118 / 3 | All | 14 | 40 | 40 | 14 | 0 |
| 4909261 / 4 | All | 21 | 25 | 26 | 18 | 0–7 |

At 33/5 four edits retain exact raw output even though the
nearest observed label in 604ih did not. A sparse list alone
can hide nearby successes. At 12/8 the exhaustive bit test
rules that out for this one-bit neighborhood. A single training
bit changes ten encoded Walsh digits in all 40 positions of
the edit test. This does not localize one damaging symbol.

The original four waveform hashes, normalized outputs and
every non-edit trace line matched 604if. Results use selected
synthetic inputs on x86_64. Edits reuse samples and cannot be
counted as independent trials. No production change, ARM
validation candidate or delivery claim. Use [604hy setup](stages604hy-results.md#reproduction)
and NumPy from tests/wid0_integrity.

~~~sh
python3 -B -m unittest test_edits604ii test_local604ih test_width604ig test_midpoint604if
python3 -B edits604ii.py
~~~

## Next check 604ij

Sindri · P0 I01 / R03. Separate individual training-symbol
sensitivity from the ten-symbol effect of a bit flip. At the
same five anchors replace each of 40 encoded training digits
by each of its three alternatives, one at a time after encoding.
Keep scored samples, native timing and all receiver decisions
fixed. Count exact raw and shared outputs by position and
compare both controls. Reject universal single-digit fragility
if any raw substitution retains truth at 12/8. Identify positions
losing truth under all three replacements. Check the unchanged
anchor, original traces and returns. These interventions need
not be realizable codewords and must never become proposals.
