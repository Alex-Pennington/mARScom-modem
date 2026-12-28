# 663 · Wrong streaming releases before the final verdict

December 28, 2026 · Sindri · I22 open · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/842676897b04403730cba89ca9352a2968e7866b/SINDRI_BACKLOG.md) · [Earlier cases](report658.md) · [Observer](release663.py) · [Checks](check663.py)

**Preliminary x86_64 baseline.** On 24 paired synthetic inputs, 389
blocks passed before finish. Six contained wrong bits. Three of the six
occurred on fresh seeds. The other 383 had at most one disagreement
with the re-encoded decisions. This is a selected diagnostic set with
related blocks and arms. No rate estimate, candidate or Pi inference.

All 12 intact and amplitude-dip controls were exact and accepted per
path. All 12 phase changes retained explicit EOM. File and stream each
lost all six accepted exacts on 300S and all six on 150S versus the matched
dips. On 300S five of six changes became accepted wrong payloads per
path, including three of four fresh changes. On 150S both paths rejected
all six changes, even the byte-exact 7000025 ramp. Wrong passing blocks
and wrong final deliveries therefore require separate checks.

## At block creation

The [native release gate](https://github.com/Alex-Pennington/mARScom-modem/blob/8441166b4dd64f29d19ceba52734959649945981/third_party/m110-modem/api/modem_rx.cpp#L2778-L2803)
compares span and local quality against separate floors. Span margin
exceeded 25 dB on every target. Values below show local margin in dB
and [FEC disagreements](https://github.com/Alex-Pennington/mARScom-modem/blob/8441166b4dd64f29d19ceba52734959649945981/third_party/m110-modem/src/modem/m110a_codec.h#L735-L753)
at creation. The observer re-encodes only already decided bits, ignoring
zero-weight inputs. No flush, truth or final verdict enters that count.
The observer also records nonzero denominators. Block numbering starts
at zero. Margins were captured with nine significant digits before rounding.

| Mode and seed | Block | Step margin / count | Ramp margin / count |
|---|---:|---:|---:|
| 300S 7000040 | 3 | +0.159 / 60 | +0.492 / 67 |
| 300S 6630101 | 3 | +0.684 / 72 | +0.134 / 59 |
| 300S 6630102 | 3 | −0.353 / 70 | +0.239 / 74 |
| 150S 7000025 | 8 | −1.059 / 39 | −0.702 / 13 |
| 150S 6630201 | 8 | −1.041 / 38 | −0.410 / 15 |
| 150S 6630202 | 8 | −1.526 / 35 | −1.371 / 15 |

300S errors stayed in block 3. Its five wrong passes had 59–74
disagreements among 359–360 nonzero decisions. On 150S the step at
7000025 also damaged **block 7**, bits 717 and 719 in byte 89. It
passed at +39.5 dB with 3/180 disagreements, just before the block 8
rejection. Block 7 already had 776 decided bits through the stream,
including 56 beyond its end. Neither fresh step repeated that spill.
The intact block 7 also scored +39.5 dB with zero disagreements.
A higher quality floor alone cannot separate this pair. Do not use
the later block 8 verdict as if available at block 7.

## Reproduction and next test

Use the [659 setup](extent659-results.md#reproduce) through assigning
job and d on Linux x86_64, GCC 14.2, Python 3.12.16. From this branch

```sh
python3 -B tests/sindri/90/release663.py . "$job" > "$d/663"
python3 -B tests/sindri/90/check663.py "$d/663"
```

The temporary task restricts arms and adds four non-survey seeds.
Stock and observed receiver bytes and non-CPU stdout must match for
each WAV. The task verifier checks the restricted roster. Require
integer parity and 0.0001 dB tolerance. A pass reproduces defects.

**664 · Sindri · falsification only.** Before considering any gate,
challenge counts of at least 3 per 150S block or 59 per 300S block
(the smallest wrong passes above). Use intact and dip controls with
the same additive noise draw scaled to 900 and 9000 PCM units on
6640101/2 for 300S and 6640201/2 for 150S. Any correct early pass flagged
on an accepted exact message defeats zero-loss separation. Require zero
wrong releases and valid losses. Preserve the production receiver.
