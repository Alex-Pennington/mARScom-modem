# 603bd · The last three payload bytes can also be overwritten

December 30 · Sindri · P0 I20 · Preliminary [frozen check](discord603bc-results.md#next-check-603bd).
The [archive scan](final603bd.py) counts only primary pairs identified
on both arms with EOM at the transmitted length and a partial word.
Each cell gives pairs and residual errors by stock → prediction.
Earlier damage is outside this count. Draw order identifies origin.

| Origin | 1 byte | 2 bytes | 3 bytes | 4 bytes |
|---|---|---|---|---|
| ARM64 | 1132 · 0 → 0 | 1216 · 0 → 0 | 1185 · 1 → 0 | 1228 · 2 → 2 |
| x86_64 | 1119 · 0 → 0 | 1205 · 0 → 0 | 1236 · 0 → 0 | 1218 · 5 → 4 |

Exactly two changed residuals, both stock errors. Six four-byte
wrong endings are identical between arms. No credit for previously
counted repairs. In local x86_64 replay of 4802485 block 7, the first
pass has 23 errors across the 40 bits. Refinement and both union
training decisions have zero. Stock recovery then adds 10 errors,
all in the payload since the marker bytes match. Prediction keeps
the exact word. Comparing any of those three earlier decisions to
the final word flags only the bad arm. No flag on either arm of
4800010, 4810362, 4900024 or 4910361. All ten normalized outputs
match the archive. Earlier agreement alone fails again. Keep the
comparison diagnostic only. Four exact controls give little evidence
about specificity and selection excludes missing endpoints.

After [603aw setup](early603aw-results.md), require the table, flags
and errors exactly and all assertions enabled.

~~~sh
python3 -B "$PYTHONPATH/final603bd.py" "$PWD/wid0-exports" marker603ak/probe
python3 -B -m unittest test_final603bd
~~~

## Next check 603be

Challenge the same final comparison on eight disjoint exact pairs,
two per origin and residual length of three or four bytes. Select
the first and last qualifying seeds at −3 dB with reported recovery
activity if available, excluding previous partial-word controls.
Require all normalized arms reproduced, zero final discrepancies on
exact controls and report any shortfall. Isolate marker-only flags.
Keep the endpoint lock.
