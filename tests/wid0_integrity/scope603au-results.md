# 603au · Earlier damage limits final-word repair

December 29 · Sindri · P0 I20 · Preliminary [scope check](transfer603at-results.md#next-check-603au).

The [counter](scope603au.py) verifies primary seed coverage, selects
payload lengths equal to 1 modulo 5 bytes and checks generated truth.
Stock and locked L are scored under the frozen rule on the same
[verified exports](lineage603-results.md). A complete missing fragment
must include the final byte and all four bytes at the marker location.
Earlier refers to every byte before the last one.

**December 29 correction from [603av](exposure603av-results.md).**
Length alone admitted 4906352 despite failed identification. Require
correct identification and enough decoded 40-bit blocks. This removes
one x86 1 ms fragment from both full-damage counts below. The original
56 full and 13 / 12 damaged counts are superseded. Frozen gate totals
are unchanged. The excluded case remains in the pair denominators.

| Scope | Pairs | Exact stock / L | Wrong stock / L | Missing short | Missing full with exact earlier bytes stock / L | Missing full with earlier damage stock / L |
|---|---:|---|---|---:|---|---|
| ARM64 | 1894 | 998 / 1006 | 134 / 126 | 734 | 21 / 21 | 7 / 7 |
| x86_64 | 1916 | 986 / 994 | 133 / 125 | 769 | 22 / 23 | 5 / 4 |
| ARM64 1 ms subset | 637 | 341 / 343 | 44 / 42 | 240 | 11 / 11 | 1 / 1 |
| x86_64 1 ms subset | 633 | 335 / 339 | 42 / 38 | 245 | 10 / 10 | 0 / 0 |

Every wrong delivery here has the actual endpoint, earlier damage
and a correct last byte. No final-byte-only or combined damage in
the delivered wrong group. Final-word repair alone therefore cannot
correct any of these 267 stock or 251 L wrong deliveries.

Among the 55 eligible full missing fragments, a perfect terminal repair
could at most recover 43 stock or 44 L. It would expose earlier
errors on 12 stock or 11 L if applied to all. One x86 record moves
from earlier damage to entirely correct payload under L. Final byte
wrong counts within the earlier-exact group are 37 stock and 38 L.
This is an oracle bound with no detector or delivery credit.
Do not promote marker recovery without a separate payload check.

After [archive setup](lineage603-results.md#reproduction) require
the table exactly. No receiver execution.

~~~sh
python3 -B "$PYTHONPATH/scope603au.py" "$PWD/wid0-exports"
~~~

## Next check 603av

For the two 1 ms earlier-damage cases 4809470 and 4906352, test
conditional byte consensus at the native lag if detected, else the
603as predecessor lag. Score stock only. Require unchanged replay,
no false pass on either endpoint with damaged earlier bytes, and
no pass on either preceding word. Contrast first earlier-exact
missing cases 4800183 and 4900993. Require both recovered exactly
in shadow before considering any further restoration. Never emit
a marker. Log true timing separately from whole-payload correctness.
