# 604ib · Four scores agree on a worse word outside the recovery gate

December 30 · Sindri · P0 I01 / I02 / I04 / R03 · preliminary shadow test.

**Keep nonzero delay recovery protected.** At 40126412/8, all four
scores would choose the same 26-error word in place of a 17-error
word. That would worsen an existing wrong delivery by nine bits.
No receiver substituted it. This is a counterexample to extending
the vote, with no new wrong delivery in either actual arm.

## What the alternate scores could see

[Plan](agreement604ia-results.md#next-check-604ib) ·
[observer](access604ib.py) · [checks](test_access604ib.py).
The observer runs the two views only after a changed nonzero
recovery. Both arms return stock. Per 40-bit word, count truth
among 1,536 same-training agreements before deduplication, then
count distinct proposals. Leader errors are gain compensated,
gain raw, phase compensated and phase raw. Distance is from the
native winner to the nearest of eight original parents. Zero here
means the list leader won. Other winners came from local edits.

| Seed / word | Refined → stock errors | Distance | Truth hits | Proposals | Leader errors |
|---|---:|---:|---:|---:|---|
| 40126412 / 8 | 29 → 17 | 0 | 0 | 7 | 26, 26, 26, 26 |
| 40126433 / 2 | 22 → 20 | 0 | 976 | 43 | 0, 0, 0, 0 |
| 40126433 / 5 | 21 → 23 | 2 | 34 | 118 | 19, 21, 0, 0 |
| 40126448 / 2 | 17 → 20 | 2 | 632 | 45 | 0, 0, 13, 0 |
| 40126417 / 9 | 0 → 21 | 1 | 1,536 | 1 | 0, 0, 0, 0 |
| 40126445 / 2 | 26 → 19 | 0 | 52 | 37 | 19, 19, 0, 0 |
| 4808118 / 3 | 5 → 0 | 0 | 407 | 1 | 0, 0, 0, 0 |
| 4803671 / 6 | 21 → 0 | 0 | 1,072 | 43 | 0, 0, 0, 0 |
| 4909261 / 4 | 7 → 0 | 0 | 334 | 8 | 0, 0, 0, 0 |
| 4909157 / 3 | 17 → 0 | 0 | 352 | 24 | 0, 0, 0, 0 |

- Of four previously unreachable wrong-delivery words, three
  gain access. At 12/8 only one raw rescore and no compensated
  rescore reached truth. Even unanimous ranking is unsafe here.
  At 33 the one agreed repair still leaves words 5 and 6 wrong.
- At 17/9 a one-bit neighbor of a shortlisted parent won by
  0.004037838084 over the initial list leader and 0.005295277206
  over the exact incoming word at delay −20. Every paired rescore
  returned that incoming word. The [mixed-word audit](marker604hz-results.md#verification-follow-up)
  now asserts the stage and marker results. At 45/2 truth became
  available, but the vote split.
- All four separate necessary-recovery controls retained their
  exact leaders. Four controls cannot bound the risk of changes
  elsewhere. Training paths share observations. They do not
  represent independent trials.

## Reproduce

Use [604hy setup](stages604hy-results.md#reproduction) from
tests/wid0_integrity. Nine synthetic inputs, ten changed words.
Both arms matched normalized stock. The five failure wave hashes
and returns matched retained workload observations. Control stock
matched the four prior 604ia local archive comparisons. This is
a local diagnostic, without new Pi evidence. Require the table
exactly and native score differences within 1e−8.

~~~sh
python3 -B -m unittest test_access604ib test_agreement604ia test_marker604hz test_stages604hy
python3 -B access604ib.py
~~~

## Next check 604ic

Sindri · P0 I01 / I04 / R03. Test whether the unique most frequent
word is the same across compensated, raw and same-path views and
remains so on deleting any one of the 64 trellis start states
(24 paths each). Use the ten stored 604ib words, the 604hy splits,
604hz low 37/4 and high 13/2 and the four 604hw words as historical
challenges. No signal generation. Abstain on any tie or empty view.
Count false confirmations including the two known absent truths,
changes to fragments or still-wrong messages, and lost controls.
Reject on any unsafe choice. Stability across these omissions
alone cannot establish independence or authorize release.
