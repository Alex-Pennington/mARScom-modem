# 603am · A known end marker resolves both final bytes

December 29 · Sindri · P0 I20 · Preliminary [conditional check](shortlist603al-results.md#next-check-603am).

The [observer](byte603am.py) fixes the location and value of the
32-bit marker retrospectively and enumerates 256 last bytes. A
separate Python packing check covers all 256 words per signal.
The unmodified 603af trial and the instrumented trial returned
identical records per seed.

| Seed | Fit lead over best rival | Prediction lead over best rival |
|---|---:|---:|
| 4804461 | 0.009376469 | 0.007440090 |
| 4808248 | 0.013357401 | 0.017939786 |

Both scores rank the transmitted byte first with no ties on both
inputs. This identifies the byte conditional on the correct marker.
It cannot establish that a marker exists. On 4804461 the unrestricted
stock fit and refined prediction each still beat the true word
[under their respective metrics](shortlist603al-results.md).
No recovery credit or change to missing status.

After [603af setup](restrict603af-results.md), require zero outrankers
and ties, absolute margin tolerance 0.000001.

~~~sh
python3 -B "$PYTHONPATH/byte603am.py" "$PWD/wid0-exports" byte603am restrict603af/probe
~~~

## Next check 603an

Use the same end blocks but replace the marker in the diagnostic
templates with each of its 32 one-bit neighbors. For each marker
record the maximum fit and maximum prediction across 256 bytes.
Require the actual marker to win both maxima outright on both seeds.
Count false markers where both scores uniquely agree on a byte,
including any whose two leads meet the weaker true leads in the table.
A false consensus rejects agreement alone. Keep every output fixed.
