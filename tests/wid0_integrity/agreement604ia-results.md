# 604ia · First-pass agreement misses all nine independent changes

December 30 · Sindri · P0 I01 / I02 / R04 · preliminary.

**Stop at diagnosis.** Retaining the incoming word when first
pass and refinement match would restore the mixed word at
40126417/9. On the [separate challenge](marker604hz-results.md#next-check-604ia)
the condition never fired. It offers no demonstrated independent
benefit, and zero losses without exposure cannot establish safety.

## Retrospective check

Of six nonzero-delay overwrites in the sixteen stored 604hy and
604hz traces, only 40126417/9 began with two matching words.
Using that word in place of the overwrite, with the released
blocks fixed, restores the first marker at 392 and all payload
bits. This also changes an incomplete return and cannot satisfy
the [604ht veto](arm604hu-results.md#detailed-report-and-decision).
The four wrong deliveries stay wrong and low 45 remains missing.
This is an oracle-checked counterfactual, never a delivery claim.

On 20 [604ar](repair604ar-results.md) and nine [604at](hold604at-results.md)
stock calls inside full payload words, 25 had unequal first and
refined error counts. Four had zero errors on both passes. Only
4802654/4 of those four underwent an overwrite, introducing 25
errors. This corroborates the mechanism outside the marker.
Three non-payload calls are excluded from that historical count.
No equality inferred from equal positive distances.

## Disjoint challenge

The [observer](agreement604ia.py) checks the pinned manifest and
all file hashes, excludes the pilot, and omits 337 seed numbers
listed in tracked WID 0 files at [a353baa](https://github.com/Alex-Pennington/mARScom-modem/commit/a353baa309ba4cdf38cce2fe8121baa280e271ba).
Use the smallest predeclared hash in each cell. EEE and WWW mean
stock, predictive and endpoint-locked outcomes are all exact
or all wrong. Architecture identifies the archive and draw order.
All replays here were local x86_64, not new pool runs.

| Origin | dB | Class | Eligible | Seed | Calls | Changed word and first / refined / final errors |
|---|---:|---|---:|---:|---:|---|
| ARM64 | −5 | EEE | 5 | 4808118 | 1 | 3 · 9 / 5 / 0 |
| ARM64 | −5 | WWW | 68 | 4807175 | 4 | 0 · 18 / 18 / 15 and 5 · 24 / 17 / 28 |
| ARM64 | −3 | EEE | 9 | 4803671 | 3 | 6 · 14 / 21 / 0 |
| ARM64 | −3 | WWW | 68 | 4802048 | 1 | 2 · 19 / 6 / 7 |
| x86_64 | −5 | EEE | 6 | 4909261 | 1 | 4 · 23 / 7 / 0 |
| x86_64 | −5 | WWW | 62 | 4900680 | 1 | 4 · 20 / 20 / 20 |
| x86_64 | −3 | EEE | 8 | 4909157 | 2 | 3 · 20 / 17 / 0 |
| x86_64 | −3 | WWW | 78 | 4909150 | 2 | 1 · 12 / 19 / 20 |

All 16 normalized archive returns matched. Of 15 stock recovery
calls, nine changed a word. Direct bit comparisons rule out
agreement even on 4807175/0 and 4900680/4. The shadow preserves
all four exact and four wrong messages including marker positions.
No incomplete case in this stratum. This small, deliberately
balanced challenge cannot estimate population risk.

## Reproduce

Follow [603 setup](lineage603-results.md#reproduction) through
verified extraction and the order523 build. Use a full clone for
the exclusion pin. From the scratch directory build or reuse
the unchanged [603bf observer](exposed603bf.py).

~~~sh
python3 -B -c 'from exposed603bf import build,observe,Path; build(Path("check604ia"),observe)'
python3 -B "$PYTHONPATH/agreement604ia.py" "$PWD/wid0-exports" check604ia/probe
python3 -B -m unittest test_agreement604ia
~~~

## Next check 604ib

Sindri · P0 I01 / I02 / R03. On the four unreachable words in
[604hy](stages604hy-results.md) and the two delay overwrites in
[604hz](marker604hz-results.md), observe the compensated and raw
training rescores even though recovery normally excludes them.
Use the four EEE repairs above as necessary-recovery controls.
Require stock output parity. Check whether truth occurs among
same-path agreements and whether the four leaders agree. Reject
coverage as a complete explanation if any damaged word is still
unreachable. Reject selection on a wrong leader or a control
regression. No substitutions, reruns of full panels or gate changes.
