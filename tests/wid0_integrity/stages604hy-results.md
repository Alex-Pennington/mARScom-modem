# 604hy · Four wrong WID 0 deliveries take two different paths

December 30 · Sindri · P0 I01 / R03 · preliminary, offline.

On the four wrong deliveries selected from the [#104 report](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/104#issuecomment-8236177549),
neither receiver delivered an exact payload. Both found the expected
end and returned the same bytes. All four matched +8 dB controls were
exact, including the first pass on the six words below. The cases
were selected after observing the result. They cannot estimate rates.

## Stage evidence

Seeds have prefix 401264. Word indices start at zero. Each entry
counts wrong payload bits out of 40 in transmitted order. Delay is
the signed value used on that call to recovery, never a second query.
The two right columns give the least Hamming distance to truth among
all 1,537 ranked entries (including the initial refinement) and the
first eight entries before the radius-two search.

| Seed / word | dB | First | Refined | Stock | Joint | Route | All | Eight |
|---|---:|---:|---:|---:|---:|---|---:|---:|
| 07 / 0 | −3 | 21 | 15 | 15 | 15 | delay 0, split | — | — |
| 12 / 8 | −3 | 14 | 29 | 17 | 17 | delay −10 | 10 | 17 |
| 33 / 2 | −5 | 19 | 22 | 20 | 20 | delay +9 | 8 | 15 |
| 33 / 5 | −5 | 22 | 21 | 23 | 23 | delay +9 | 10 | 18 |
| 33 / 6 | −5 | 24 | 20 | 20 | 20 | split, outside recovery | — | — |
| 48 / 2 | −3 | 23 | 17 | 20 | 20 | delay +10 | 10 | 17 |

**Reject ranking alone for three of the four messages.** Four
words went through nonzero delay recovery. Even a perfect choice of
eight parents from those lists could not reach truth within two bits.
None of the six failures began with an exact first pass or went
through the weak or pending exclusion.

For the two split votes, check all 1,536 training paths. Columns are
gain with and without compensation, then phase in the same order.
Ranks start at one. Repeated paths are counted only for support.

| Word | Training paths equal to truth | Same-path agreements on truth | Distinct joint words | Truth ranks | Leader errors |
|---|---:|---:|---:|---|---|
| 07 / 0 | 1 | 739 | 41 | 1, 1, 1, 2 | 0, 0, 0, 24 |
| 33 / 6 | 0 | 5 | 74 | 10, 2, 14, 11 | 17, 17, 23, 23 |

The latter rescorings introduced truth despite its absence among
the training words. Neither split met the frozen consensus rule.
Changing the vote after seeing 07 would still leave three damaged
messages. Preserve the veto and investigate access on the four
nonzero delay failures separately.

## Reproduction

Use the [604ht setup](screen604ht-results.md#reproduction) in
tests/wid0_integrity. Tested on Linux x86_64, GCC 14.2, Python 3.12.
The [probe](stages604hy.py) instruments only a temporary build.
No fixture bytes enter scoring in the receiver.

~~~sh
python3 -B -m unittest test_stages604hy test_views604hw test_screen604ht
python3 -B stages604hy.py
~~~

All eight inputs matched the plain workload locally on waveform
SHA-256, reference, both states, endpoints, block counts, bytes and
vote decisions. The workload adds a gain column and prints phase to
17 digits versus 12 here. Compare phase within 6e-12 relative and
omit the extra column. The public command builds both arms from the
same research kit. The four controls share their low partner's seed
and settings apart from SNR. This checks trace parity and the
published per-word breakdown, without independently verifying Pi
receipts. No changed receiver policy or new validation candidate.

## Next check 604hz

Sindri · P0 I02 / I03 / I20. In low 17, 37, 45 and high 13,
test whether a damaged last payload word alone explains the missing
end. Pair each with the opposite SNR and require the same parity
checks. Count payload and marker errors separately at the known
boundary, zero-fill excluded. Identify any pending or rejected word.
Require all 32 marker bits released before attributing a failure
solely to corruption. Test whether restoring only the last mixed
word would suffice, holding release fixed. Preserve the fragment veto.
