# 604by · Four missing signals separate into three exit mechanisms

December 30 · Sindri · R05 / R04 · Preliminary
[observer check](influence604bx-results.md#next-check-604by).
The four unaligned signals are accounted for. Both receiver arms
agree on the exit classes. No marker was declared in these cases.
Keep the K=9 exclusion and weak-block checks. The 29 wrong bits
below are in an unfinished buffer, not a completed delivery.

| Seed | dB | Lock | Count sequence | WID / interleaver / K | Result |
|---|---:|---|---|---|---|
| 30126411 | −3 | single | 21 | 12 / 1 / 9 | Checksum passes on raw 792. No payload attempt |
| 30126411 | +8 | nine | 2,1,0 | 0 / 1 / 7 | Exact 120 bits |
| 30126413 | −3 | single | none | unavailable | No valid down-count |
| 30126413 | +8 | nine | 2,1 | 0 / 1 / 7 | Stops before block 3 |
| 30126414 | −3 | nine | 2,1,0 | 0 / 1 / 7 | Stops before block 1 |
| 30126414 | +8 | nine | 2,1,0 | 0 / 1 / 7 | Exact 216 bits |

All fixtures send three nine-fixed frames and raw 17. The single
lock on 30126411 at −3 dB reports data start 35,965.22 samples,
versus a nominal 8,832 before channel and clock and 8,837.43
on the paired high input. The sole count 21 is outside the sent
sequence. This extends the [636 failure class](entry636-results.md).
No alternate-header retry. The 637 test still lacks an independently
verified legal unsupported-K=9 negative. No countdown on 30126413
at −3 dB means no WID vote. Do not interpret the zero raw field
there as WID 0.

## Where output stops

Zero-based indices. Each rejected block has a weak correlation
below 0.25 and disagreement between first and refined bits. The
buffer is not pending and the input has not ended. No inference
about an undetected marker is needed. The expected end is at
216 bits on both signals.

| Seed / dB | Reported data sample | Block / quality | Start timing correction | Prefix errors | First errors | Refined stock / flat errors |
|---|---:|---|---:|---|---:|---|
| 30126413 / +8 | 8833.11 | 3 / 0.184948 | −0.031040 | 0/120 | 19 | 15 / 22 |
| 30126414 / −3 | 8848.24 | 1 / 0.172533 | −0.775288 | 29/40 | 16 | 21 / 17 |

30126414 at +8 starts at 8848.13. Similar start timing alone
does not imply equal tracking. Do not attribute these stops to a
specific path from the offsets. [Exit](exits604by.py) and
[location](location604by.py) observers each match the uninstrumented
waveform hash and normalized output on six signals, two arms per
signal. The same seed supplies both levels. Do not count observers
or arms as independent trials.

Build the [604bq](fresh604bq-results.md) baseline in external scratch
or reuse it. Require exact discrete fields and timing within 0.01
sample, quality within 0.00001.

~~~sh
P=tests/wid0_integrity
# If starting with an empty scratch directory D
python3 -B "$P/kit604ab.py" "$D/baseline"
python3 -B "$P/exits604by.py" "$D"
python3 -B "$P/location604by.py" "$D"
~~~

## Next check 604bz

Sindri, R04 / R05 / I01. On the four 604bq seeds cross −3 and
+8 dB noise amplitudes before and after the nominal clock-adjusted
payload boundary, before the common receive filter. Keep noise draws,
payload and paths fixed. Match both uniform waveforms and both
arms to baseline. Compare both mixed directions. Determine whether
the two ID misses follow preamble noise alone and whether the
29-error prefix and weak stops follow payload noise alone. Check
30126412 as the paired exact control. Separate filter memory and
receiver state from any causal interpretation. No alternate lock,
relaxed gate or header retry.
