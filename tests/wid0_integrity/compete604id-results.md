# 604id · Correct word choices still fail the message checks

December 30 · Sindri · P0 I01 / I04 / I20 · preliminary.

**Reject all three extensions.** Every matched word was correct
on this selected set. Each rule that changed a recovery would
leave 40126433 wrong after changing its payload. Outside recovery,
the gain rule would change the incomplete 40126437 return.

[Plan](modes604ic-results.md#next-check-604id) ·
[scorer](compete604id.py) · [tests](test_compete604id.py).
Use the stable word only with at least two distinct proposals
and a lead above 1e−8 on both designated columns or on all four.
Keep the released stock blocks fixed, group by seed, scan for
the first marker after substitution and score whole messages.
Any change to an incomplete return is vetoed even if it would
restore its marker. This is an offline calculation with no new
decodes. No gain or loss in an actual receiver is claimed.

| Required leaders | Subset | Matched words | Changed | Wrong choices | Effects on changed messages |
|---|---|---:|---:|---:|---|
| Gain | Nonzero recovery | 3 | 2 | 0 | 48 exact, 33 still wrong |
| Gain | Ordinary | 2 | 2 | 0 | 07 exact, 37 fragment |
| Phase | Nonzero recovery | 2 | 1 | 0 | 33 still wrong |
| Phase | Ordinary | 0 | 0 | 0 | None |
| All four | Nonzero recovery | 2 | 1 | 0 | 33 still wrong |
| All four | Ordinary | 0 | 0 | 0 | None |

There were 14 words across 12 seeds. The suffixes in the table
follow 401264. Word 2 on 33 would improve, but words 5 and 6
still carry 43 errors combined. None of four exact controls would
be lost, including the false agreement on 4909261/4. The singleton
on 17 is ineligible. Results share waveforms and were conditioned
on prior outcomes. The historical 604hw traces have no score rows
and contribute nothing here.

## Reproduce

Use the [604hy setup](stages604hy-results.md#reproduction).
The public entry point reconstructs the retained inputs in scratch
when run from tests/wid0_integrity.

~~~sh
python3 -B -m unittest test_compete604id test_modes604ic
python3 -B compete604id.py
~~~

## Next check 604ie

Sindri · P0 I01 / R03. On stored traces measure the minimum
same-path Hamming distance between the compensated and raw
rescores when either equals truth. For the sole raw hit on
40126412/8, count the distinct raw and compensated words admitted
at that minimum and how many start states support truth.
Contrast the other five 604ib damage sites and four exact
controls. Reject near-agreement within two bits if it cannot
restore access. Reject requiring two supporting states if it
loses the sole hit. Do not tune the radius or select by truth.
