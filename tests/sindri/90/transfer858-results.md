# 858 · The sign effect transfers to two centered 150S errors

December 29 · Sindri · P0 I22-L · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/a222d34e4e2697e4fd1b973e7a51bd28590f818a/SINDRI_STATUS.md)

**Pass the attribution check only.** Replacing the direction of
every strictly opposed repeat in block 7 clears both earlier
[835](half835-results.md) wrong decodes at stock magnitudes.
The two full clips retain exact payloads. The gain arm still fails
its gate on both. Do not credit a delivery or combine its decoded
payload with another arm's acceptance flag.

| Seed | Clip scale | Opposed repeats | Stock errors | Sign substitution errors | Gain accepted |
|---|---:|---:|---:|---:|---|
| 8350101 | 1 | 111 | 0 | 0 | no |
| 8350101 | 0.16 | 140 | 6 | 0 | yes |
| 8350102 | 1 | 147 | 0 | 0 | no |
| 8350102 | 0.16 | 160 | 9 | 0 | yes |

There is no separation by count alone. The exact full 8350102
has more opposition than scaled 8350101. The affected block is
known in this experiment. These are existing cases disjoint from
[855](swap855-results.md), with paired scales. No end-to-end
candidate, release mechanism or new validation request. Test whether
an intervention outside the known block damages prior correct
records on the shifted cases and matched replacements.

## Reproduction

Use the [852 observer build](terms852-results.md#reproduction).

```sh
python3 -B "$p/transfer858.py" "$d/build831"
```

The [check](transfer858.py) reconstructs all 180 combined terms,
compares every online payload bit with both native arms and checks
the 835 gate scores within 0.00001 dB. Keep zeros unchanged.
Require the exact table and zero new wrong positions. Neither
the measurements nor this test relax any integrity protection.
