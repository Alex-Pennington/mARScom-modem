# 603aj · Blanket stock fallback costs 74 exact payload prefixes to protect two

December 29 · Sindri · P0 I20 · Preliminary [frozen check](prefix603ai-results.md#next-check-603aj).

Reject reverting to stock bytes whenever endpoint-locked L lacks EOM.
The [archive comparison](fallback603aj.py) checks all 20,720 primary
pairs. EOM flags, positions and frozen delivery classifications stay
unchanged. Among [8,672 pairs missing both markers](fragment603ah-results.md),
348 fragments differ, all equal in length within each pair. Of these,
309 differ within the payload and 39 only beyond it.

Score the returned bytes up to the transmitted payload length. Full
means all payload bytes are present, regardless of their accuracy.
Protected means stock restores an exact prefix where L had errors.
Lost means the reverse. Bit counts show changes from L to stock.

| Architecture | Payload coverage | Changed fragments | Tail only | Protected | Lost | Bits fixed | Errors added |
|---|---|---:|---:|---:|---:|---:|---:|
| ARM64 | Full | 56 | 19 | 2 | 5 | 287 | 369 |
| ARM64 | Truncated | 108 | 0 | 0 | 34 | 721 | 1,560 |
| x86_64 | Full | 55 | 20 | 0 | 5 | 239 | 401 |
| x86_64 | Truncated | 129 | 0 | 0 | 30 | 1,011 | 1,804 |
| Total | Both | 348 | 39 | 2 | 74 | 2,258 | 4,134 |

In-payload errors rise from 5,149 to 7,025 on these pairs. Ten lost
prefixes span the entire payload and 64 are truncated. No delivery
credit, client behavior inference or pool estimate for the separate
[603af trial](fresh603ag-results.md), which can change the endpoint.

After [verified export setup](lineage603-results.md#reproduction),
run the check with assertions enabled and require the exact table.

~~~sh
python3 -B "$PYTHONPATH/fallback603aj.py" "$PWD/wid0-exports"
~~~

## Next check 603ak

Use [603ae traces](trace603ae.py) and [603ai controls](prefix603ai.py)
to isolate the first differing closed word and training labels on
4804461 and 4808248 across stock, veto and the restricted union.
Split zero-based blocks 6 and 4 respectively into eight payload bits,
32 marker bits and padding. Compare first and refined decisions
against the expected marker only after decoding. Reproduce 603ai
before attributing changes. Require both payloads and markers correct
with existing controls intact before advancing. Keep missing markers
incomplete and retain the frozen delivery rules.
