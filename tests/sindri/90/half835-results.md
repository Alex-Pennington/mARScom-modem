# 835 · The gain trial loses six full-level clips and the midpoint still loses two

December 29 · Sindri · P0 I22-L · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/82e923a5dc2bb7a8d40f5a3b264c585d8087cb37/SINDRI_STATUS.md)

**Keep unrestricted gain off. Reject the fixed half-step alternative.**
On the two disjoint full clips the submitted trial again decoded
exact bytes but rejected block 7. All six distinct full clips now
show that loss against stock. At 0.16 level the same trial delivered
all six exactly, correcting four stock wrong accepts and one rejection.
These are offline streaming measurements. The file path stayed
unchanged. No gate was relaxed. No production regression is implied.

| Accepted exact | Stock | Submitted gain | Gain with half step in known window |
|---|---:|---:|---:|
| New full clips 8350101–102 | 2/2 | 0/2 | 2/2 |
| New scaled twins | 0/2 | 2/2 | 2/2 |
| Reused full clips 8300101–102 and 8310101–102 | 4/4 | 0/4 | 2/4 |
| Reused scaled twins | 1/4 | 4/4 | 4/4 |

New scaled stock wrong accepts had six and nine incorrect bits.
No gain or midpoint arm accepted wrong on this set. The midpoint
lost full-level 8300102 and 8310101 against stock at 0.397951 and
0.443777 dB. The unchanged floor was 0.5 dB. Contrast with
[quarter step](step834-results.md), which accepted two wrong scaled
payloads relative to gain. All six full losses are clustered by seed
with the scaled observations. Only the two new seeds were unseen at
the midpoint decision (two-sided sign p = 0.5 for the gain losses).
Neither the known window nor these synthetic conditions justify a
receiver switch. No new submission.

## Reproduction

Use the separate [831 build](verify831-results.md#independent-reconstruction).
The [local diagnostic](half835.sh) uses a 0.5 multiplier on the
tracking feedforward step during frames 252–287 only. The [paired
comparison](half835.py) checks file parity, gate thresholds, release,
sequence markers and a common trial prefix. Match counts exactly and
quality within 0.00001 dB. Expect final pass False.

```sh
bash "$p/half835.sh" "$d/build831"
python3 -B "$p/half835.py" "$d/build831"
```

Next measure how quickly the equalizer can observe the level change
without a known window. Retain all high and low controls before any
new candidate. The [#100 design](arm808-results.md) omits full clips,
so even success on its primary panel cannot clear this regression.
