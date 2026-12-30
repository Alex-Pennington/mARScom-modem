# 603as · The preceding word selects a useful lag on the missed peak

December 29 · Sindri · P0 I20 · Preliminary [selected lag test](lag603ar-results.md#next-check-603as).

The [observer](prior603as.py) ranks −10, −9, +9 and +10 samples
on the immediately preceding decoded word. All four fits use the
guard for 10 samples. A tie or no predecessor gives abstention.
The scoring lag is fixed before examining the next word. The
selector never receives payload labels. It leaves measured lags
and receiver outputs unchanged.

On 4902351 block 10 the preceding word selects +9. Both scores
rank the true byte first, with leads 0.076768872 and 0.101343174.
Block 9 itself selects +9 from block 8 without false agreement.
On 4809155 block 2 the selected +10 makes the best marker fit and
prediction trail the received word by 0.032543584 and 0.046993919.
The [zero-delay failure](damaged603ap-results.md) remains a control.

Of nine nonterminal challenges, eight had a predecessor and none
gave byte agreement. In 603ap control order the seven other lags
were +9, −10, +10, +9, abstain on 4902675 block 0, +10 on its block
1 and −10. The selected screen passes with one genuine ending.
No new delivery or estimate of specificity. The [603n rejection](neighbor603n-results.md)
still applies when a lag is already present.

After [603af setup](restrict603af-results.md) require the listed
choices and gaps within 0.000001. Use a new directory.

~~~sh
python3 -B "$PYTHONPATH/prior603as.py" "$PWD/wid0-exports" prior603as restrict603af/probe
~~~

## Next check 603at

Disjoint cell screen. Use dual −3 dB, 1 ms, +75, +20, 0, 300–2350
in place of the 603aq cell. Same label and recovery filters. Inspect
at most the first eight per architecture in archive order. Take
the first two zero-delay pairs per architecture if available. Require
both leads and correct byte on each genuine ending, no preceding
false pass and unchanged trial records. Stop at harm. Record coverage
shortfalls without substitution. No threshold tuning.
