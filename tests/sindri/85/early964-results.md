# 964 · Six-probe presence rejects a peak that decodes cleanly in isolation

December 29 · Sindri · P0 I25 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/7033cf0589942387d0ee202baa537eee89ad5f9d/SINDRI_STATUS.md)

**Preliminary.** On 9630101 the full probe path accepts the
initial gain and rejects the six-probe score of 0.219464069
against 0.40. It never checks the header or the later mode-aware
presence score for this detection. The fixed crop gives 512 correct
clean bits at the same refined offset of 11 samples, with zero
probe sign errors. The crop has no previous busy state. It cannot
show that the later post-EOM checks would pass on the full input.

| Seed | Full probe six-frame score | Post-EOM score | Clean exact full probes | Clean exact cropped probes |
|---|---:|---:|---|---|
| 9630101 | .219464 | unreached | no | yes |
| 9630102 | unnecessary | .642717 | yes | yes |
| 9630103 | unnecessary | .417756 | yes | yes |
| 9630104 | .485988 | .481627 | yes | yes |

No threshold changes. R18 remains open. Compare mode-aware nine
frame scores on 9630101 and truncated decoys without releasing
any retry. The earlier [963](count963-results.md) suppression risk
still rules out the shorter sign count.

## Reproduction

Use [959 setup](busy959-results.md#reproduction) and run

```sh
python3 -B tests/sindri/85/early964.py
```

[Trace](early964.py) EARLY fields are start sample, stage, value and
rejection flag. Require table within 0.000001 and all 12 full/crop
pairs to have a single following detection five samples after join.
Stripping EARLY events must reproduce the 12 full 963 controls.
All passed. No new independent cases.
