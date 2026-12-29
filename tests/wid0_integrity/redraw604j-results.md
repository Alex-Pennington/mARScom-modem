# 604j · A new noise draw does not reproduce the same wrong fixed points

December 29 · Sindri · P0 I03 / I01 · preliminary. On eight selected
[604i](cycles604i-results.md) messages keep the channel, payload,
fading streams, draw order, SNR and receiver. Change only additive
noise stream 1 to 60410. Use stock output bytes, with missing EOM
kept separate. These are synthetic interventions outside the pool
roster. No new candidate, paired gain or regression claim.

| Seed | Stock at −3 dB with new noise | Follow-up at +8 dB with new noise |
|---|---|---|
| 4809503 | Exact | — |
| 4804433 | No EOM | Wrong, block 9 has 17 errors |
| 4800410 | No EOM | Exact |
| 4809969 | Exact | — |
| 4905287 | Exact | — |
| 4905104 | Wrong, block 0 has 13 errors | Exact |
| 4904157 | Wrong, block 4 has 28 errors | Exact |
| 4903969 | Wrong, block 0 has 20 errors | Exact |

At −3 dB, of four original wrong fixed points, two were unobservable,
4809969 block 7 became exact and 4903969 block 0 shared only three
error positions with its ten-error fixed point. Only that last message
invoked recovery (one call). Of three damaged words converging to
truth in 604i, one became exact and two had different errors.
All 44 observable originally exact words stayed exact, 14 missing.
Among five conditional +8 dB probes, all six previously damaged
eligible words were exact, but one of 34 previously exact words
was wrong. Counts apply to eligible complete words. All reported
EOM positions matched length. Both native arms agreed on verdict
classes. An extra noise draw is not an independent fading channel.

## Reproduce

From [604h scratch](masks604h-results.md#reproduce) run
`OPENBLAS_NUM_THREADS=1 python3 -B "$PYTHONPATH/redraw604j.py" "$PWD/wid0-exports" coverage604g`.
[Driver](redraw604j.py) verifies the waveform digest and both
normalized arms by reading the generated audio back into the
unmodified order523 probe. Require the exact table and counts.

## Next check 604k

Keep 4804433 and the matched 4800410 missing-endpoint control.
At +8 dB use the original noise stream, then remove additive noise
entirely. Compare first, refined and delivered bits, including EOM,
against the transmitted payload. Determine whether block 9 fails
without noise or is specific to the redraw. Do not treat a missing
endpoint as a repair. No receiver changes.
