# 604dn · Prior support permits two wrong substitutions

December 30, 2026 · Sindri · P0 I01 / R04 · preliminary

**Reject.** Both known controls behaved as expected. On six
disjoint controls, exact delivery stayed 2/6 with no loss or new
wrong accept. However, both short-path wrong payloads changed
and remained wrong. The two longer wrong payloads and both exact
messages were byte-identical. No endpoint changes.

[Plan](prior604dm-results.md#next-check-604dn) · [temporary receiver](coupled604dn.py) · [trace tests](test_coupled604dn.py)

| Set | Seed | Errors stock → test | Switched blocks | Second comparison blind / prior |
|---|---:|---:|---|---:|
| Known | 4807680 | 13 → 0 | 1 | — |
| Known | 4906657 | 51 → 51 | None | −0.006027 / +0.007212 |
| Short | 4808480 | 21 → 18 | 0, 1 | −0.042796 / −0.037537 |
| Short | 4902755 | 31 → 17 | 3, 4 | −0.017567 / −0.014614 |
| Longer | 4807557 | 14 → 14 | None | +0.003413 / +0.001276 |
| Longer | 4901004 | 46 → 46 | None | +0.006995 / +0.007702 |
| Exact | 4807535 | 0 → 0 | None | — |
| Exact | 4807527 | 0 → 0 | None | — |

Both short-path first decisions switched without prior support.
The next decisions favored the incoming word even at the previous
native peak magnitude. Agreement on delay therefore fails as a
message integrity check. Each comparison used the previous native
winner, regardless of which word the temporary receiver emitted.
The delay state resets per decode. Local waveform hashes, flat arm,
archive stock fields and endpoint checks passed. Selected x86_64
diagnostics only. No production change or ARM candidate.

## Reproduce

Use the same X and B as [604dl](message604dl-results.md#reproduce).
Require identical decisions and errors, displayed margins within 1e−6.

~~~sh
P=tests/wid0_integrity
OPENBLAS_NUM_THREADS=1 python3 -B "$P/coupled604dn.py" "$X" "$B"
(cd "$P" && python3 -B -m unittest test_coupled604dn)
~~~

## Next check 604do

Sindri, I01 / R04. On the two disjoint failures, recover the incoming
and native word errors and verify the 604dn decisions. Compare the
best possible choice of those two words at each block against using
the generated five-sample spacing, maximizing over both signs. Use
4807680 and 4906657 as stored controls. If the two-word oracle leaves
errors, reject delay selection alone for complete recovery. Separate
word availability from ranking, no reference-driven decoder.
