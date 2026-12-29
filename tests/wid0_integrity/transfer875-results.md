# 875 · The strong-control sign pattern fails on disjoint weak seeds

December 29 · Sindri · P0 I20 / W39 · [Frozen comparison](strong874-results.md) · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/a4d8a79f45dce839056ddb64820fd862725e6712/SINDRI_STATUS.md)

**Reject the direction as a transferable warning.** The four strong
settings had more stock wrong deliveries per input than their sign
reversals in only three of six original platform and SNR strata.
That fails the six-of-six screen. Switching platforms also gives
three of six. No reason to adjust an integrity gate. Controller
table only, exploratory and disjoint by seed. The public primary
outcomes were already available. This is not a blinded experiment.

Counts are exact / wrong / missing. The first side retains the
offset and clock sign of the corresponding +8 dB wrong cell.
The second side reverses both signs using different seeds. L is
the frozen common-endpoint policy. Each arm on the same side uses
the same inputs.

| Platform | dB | n each | Stock first | Stock reverse | L first | L reverse |
|---|---:|---:|---|---|---|---|
| ARM64 | −5 | 192 | 59/18/115 | 51/19/122 | 61/16/115 | 53/17/122 |
| ARM64 | −3 | 192 | 110/18/64 | 101/7/84 | 112/16/64 | 102/6/84 |
| ARM64 | −1 | 192 | 145/11/36 | 141/10/41 | 145/11/36 | 141/10/41 |
| x86_64 | −5 | 64 | 18/2/44 | 23/2/39 | 18/2/44 | 24/1/39 |
| x86_64 | −3 | 64 | 39/3/22 | 32/6/26 | 39/3/22 | 32/6/26 |
| x86_64 | −1 | 64 | 47/6/11 | 53/4/7 | 47/6/11 | 54/3/7 |

At −3 dB ARM64 had 11 more wrong outcomes but 20 fewer missing.
A higher wrong count can coincide with more exact deliveries.
In the separate platform swap the stock wrong counts were ARM64
5/3, 4/4, 6/5 (first/reverse, n=64 each) and x86_64 10/14,
16/20, 6/5 (n=190,192,192 each). Two pilot rows per side are
excluded in the first x86 swap stratum. No individual attribution.

## Reproduction

Use [874 inputs](strong874-results.md#reproduction-and-limits).

```sh
cd tests/wid0_integrity
python3 -B transfer875.py "$PUBLIC_COMMENT_8020589229"
python3 -B -m unittest test_transfer875
```

The [audit](transfer875.py) checks all 20,720 primary counts against
the roster and confirms 108 WEE and one EWW. It uses 48 distinct
platform cells. [Three tests](test_transfer875.py) pass. Retain L
rejection and factor 2. Next reconcile every public cell against
authenticated receipts, accounting for pilot membership explicitly.
Keep the strong cases open pending identification and payload review.
