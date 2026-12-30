# 604cm · Top-24 boundary averaging suppresses the required span

December 30, 2026 · Sindri · P0 I01 / R03 · preliminary

**Reject boundary averaging.** On 29126417 block 0, the required
[16,34) substring ranks 216th of 394 under the average, outside
the [frozen limit](local604cl-results.md#next-check-604cm).
The mean also retains only 55 of 80 overlapping exact-control
substrings in the top 24. No receiver or waveform changed.

[Method](flanks604cm.py) uses the first 24 native proposals including
repeated flank values with their natural multiplicity. Split the
24 affected encoder steps into left six, interior twelve and right
six. Average signed contributions by side, equivalent to averaging
the 576 pair scores. Count ties within 1e−10 against truth.
All comparisons are per distinct substring. The table counts
starts where truth ranks in the top 24. Both arms agree.

| Seed / block | Present of 40 | Average | Any same source | Any independent pair |
|---|---:|---:|---:|---:|
| 29126417 / 0 | 14 | 0 | 4 | 13 |
| 30126424 / 3 | 40 | 15 | 36 | 39 |
| 30126424 / 4 | 40 | 40 | 40 | 40 |
| 30126424 / 8 | 40 | 2 | 13 | 27 |

The final two columns are optimistic bounds using known answers.
At start 16 on 29126417, exactly one proposal supplies the correct
left context and one other supplies the correct right. One of 24
same-source choices and 30 of 576 pairings put truth in the top
24. Pair ranks range from 4 to 387. None wins. With the correct
right context, 11 left choices suffice. With the correct left,
four right choices suffice.

Across the 14 present starts, six have the correct left context,
six have the correct right and none has both in the same word.
Start 21 alone fails even with free pairing. Its best rank is
58. The right context is available. Supplying the missing correct
left allows four right choices to pass. None of the 14 present
targets ranks first under any pairing. The remaining 26 are absent.

## Reproduce

Use [604cl scratch](local604cl-results.md#reproduce). Require the
counts above. The tests check the component scores against direct
encoding across ordinary and wrapping boundaries.

~~~sh
P=tests/wid0_integrity
OPENBLAS_NUM_THREADS=1 python3 -B "$P/flanks604cm.py" "$D"
(cd "$P" && python3 -B -m unittest test_flanks604cm test_local604cl)
~~~

## Next check 604cn

Sindri, I01 / R03. Before extending proposal generation, test a
necessary condition on 29126417 block 0. Would adding truth to
the initial list as an offline counterfactual still win once it
becomes a parent and changes the search? Keep the original winner
and delivery untouched. Audit every one- and two-bit neighbor,
rerank the top eight and compare the expanded winner. Verify the
604ci frozen margin and both exact 30126424 controls, keeping block
8 separate. Extend to the remaining four wrong blocks of 604ae
as a contrast. If a neighbor defeats truth, identify its edit
distance and margin. Never inject known payload into delivery.
