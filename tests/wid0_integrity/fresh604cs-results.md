# 604cs · Fresh wrong delivery outside the first 64 starts

December 30, 2026 · Sindri · P0 I01 / I04 / R03 · preliminary

**Both arms accept the same 23 wrong bits at the true 256-bit endpoint
on 32126442 at −4 dB.** All errors fall in full word 1 (zero based).
The first pass has 16 errors. Refinement has 25 native and 23 flat.
Both final searches return the same wrong word. The nearest of the
first 64 proposals differs from truth by 11 bits on both arms.
Five edits of at most two bits can change at most ten bits, even
without a score constraint. The nearest of all 1,537 entries is
seven bits away. Distance alone cannot establish a path from there.

## Frozen comparison

[Plan](ordering604cr-results.md#next-check-604cs) ·
[Observer and exact panel](fresh604cs.py) · [tests](test_fresh604cs.py).
All eight waveform digests were distinct, each pair had the same
payload, and the observer matched the uninstrumented 604ab digest
and both result records on every input. Arms share a waveform.
The flat arm disables phase compensation on 40-symbol decisions.
The table counts each signal once. Both arms had the same endpoint
outcomes. Prefix errors are native / flat on available payload bits.

| Seed | Payload bits | −4 dB | +8 dB |
|---|---:|---|---|
| 32126441 | 416 | 12 blocks, missing EOM, 23 / 30 errors in 416 | Exact |
| 32126442 | 256 | Wrong EOM delivery, 23 / 23 errors in 256 | Exact |
| 32126443 | 472 | No ID, zero blocks | Missing EOM, 0 / 0 errors in 240 |
| 32126444 | 152 | Exact | Exact |

No invalid lengths or differing exact outcomes. The +8 dB stop on
32126443 occurs at block 6, after six complete words. A correct
partial prefix is still a miss. No extension of the frozen sample.
This is one shared baseline failure, with no evidence here of a
new regression between arms. No population estimate or validation
of the seven-score dominance result on fresh data.

## Reproduce

Linux x86_64, GCC 14.2, Python 3.12.16 and NumPy 2.3.5.
Use a scratch directory outside Git. Keep assertions enabled.

~~~sh
P=tests/wid0_integrity
D=$(mktemp -d)
python3 -B "$P/kit604ab.py" "$D/baseline"
OPENBLAS_NUM_THREADS=1 python3 -B "$P/fresh604cs.py" "$D"
(cd "$P" && python3 -B -m unittest test_fresh604cs)
~~~

## Next check 604ct

Sindri, I01 / R03. On 32126442 at −4 dB score the absent correct
word 1 and all 820 one- or two-bit neighbors after decoding as in
[604cn](parent604cn-results.md). Require unchanged waveform, both
records and original search reconstruction. If truth wins after
reselecting parents, coverage alone suffices in this fixed comparison.
If it loses, distinguish a higher original rival from newly introduced
neighbors. Do not insert reference information into the receiver.
Keep 32126443 for an independent stop diagnosis and 32126441 for
separate marker analysis.
