# 603bb · Six shared wrong releases confined to the last partial word

December 29 · Sindri · P0 I20 · Preliminary [scope challenge](visited603ba-results.md#next-check-603bb).
Restrict primary records to identical stock and prediction payloads
at correct identified EOM. Exclude length 5k+1 already studied.
The [driver](partial603bb.py) splits the payload at a 40-bit boundary.

| Origin | Exact | Complete words only damaged | Partial only | Both |
|---|---:|---:|---:|---:|
| ARM64 | 4328 | 402 | 2 | 0 |
| x86_64 | 4324 | 396 | 4 | 0 |

All six partial-only wrongs have 32 payload bits and eight marker
bits together. On replay, complete-word checks miss all six.
Extending the same comparison to the word containing those 32 bits
flags all six at the final payload word. No control flags. This checks
disagreement anywhere in that word, including its marker portion.

| Wrong seed | Wrong bits | Exact control | Payload bytes wrong / control |
|---|---:|---|---|
| 4904523 | 3 | 4907115 | 59 / 59 |
| 4800463 | 5 | 4801597 | 54 / 59 |
| 4800542 | 7 | 4805240 | 39 / 49 |
| 4903891 | 14 | 4909075 | 39 / 24 |
| 4907151 | 3 | 4905693 | 59 / 29 |
| 4909872 | 10 | 4908900 | 59 / 59 |

The first row passed the original same-length check. Neither ARM
case had a same-length match in its cell. For the five additional
cases the exploratory comparison keeps settings and residual length,
chooses nearest length then lowest seed. Keep these separate.
Both complete-only wrong anchors 4800095 and 4900264 flagged at
blocks 3 and 1 respectively under both checks. Their same-length
controls 4802039 and 4904314 stayed clear. Single-path prediction-only
exact 4810983 also stayed clear. Normalized prediction outputs
matched on all 17. The warning detects disagreement only. No repair,
delivery veto or authority to accept a message. Keep the lock.

After [603aw setup](early603aw-results.md), require exact counts.

~~~sh
python3 -B "$PYTHONPATH/partial603bb.py" "$PWD/wid0-exports" marker603ak/probe
python3 -B -m unittest test_partial603bb
~~~

## Next check 603bc

Among primary payloads of 5k+4 bytes challenge the partial word
alone on every remaining aligned arm with a wrong final four bytes.
Trace both arms on 4809615 and 4903103, scoring missing separately.
Compare each training disagreement with the actual final decision
and distinguish payload bits from the eight marker bits. Test first
and last shared exact 5k+4 records per origin outside 603bb.
Require all damaged endings flagged with no exact flag. No changes.
