# 603at · Preceding-word lag transfers to four genuine endings

December 29 · Sindri · P0 I20 · Preliminary [frozen disjoint check](prior603as-results.md#next-check-603at).

The [observer](transfer603at.py) traverses a separate 1 ms dual-path
cell at −3 dB, +75 Hz, +20 ppm, equal tap power and 300–2350 Hz.
Four of six ARM-origin records were excluded for nonzero detected
delay. Both x86-origin records inspected had zero detected delay.
All four included replays matched their uninstrumented trial records
on identical input bytes. All earlier and terminal comparisons use
the immediately preceding received word for lag selection.

| Seed | End block | Previous / end lag | End fit lead | End prediction lead |
|---|---:|---|---:|---:|
| 4803646 | 8 | +10 / +10 | 0.057967435 | 0.104044766 |
| 4804942 | 3 | −10 / −10 | 0.068263851 | 0.096444574 |
| 4900892 | 9 | −9 / −9 | 0.109834792 | 0.171795328 |
| 4901540 | 6 | −10 / −10 | 0.128300947 | 0.183909957 |

All four terminal bytes win uniquely and meet both frozen leads.
No preceding word gives agreement. Pass this conditional diagnostic
only. These archive cases were selected for exact endpoints, so
there is no new receiver gain, ARM execution or false alarm estimate.

After [603af setup](restrict603af-results.md) require exact choices
and absolute lead tolerance 0.000001.

~~~sh
python3 -B "$PYTHONPATH/transfer603at.py" "$PWD/wid0-exports" transfer603at restrict603af/probe
~~~

## Next check 603au

Measure the scope of conditional final-byte repair on the verified
primary pairs with one payload byte plus EOM in the final word.
Separate stock and locked L. For wrong exact-length deliveries,
count final-byte-only, earlier-only and combined damage. For missing
outputs with a full final block, count exact preceding payload versus
earlier damage. Split by architecture and 1 ms dual path. Treat
exact preceding bytes as an optimistic bound, never a selection rule.
Use the result to choose an exposure control before any restoration.
