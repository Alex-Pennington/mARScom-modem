# 880 · Two false preferences persist with noise removed

December 29 · Sindri · P0 I23-T · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/5207cbf1db24a4ae6066917fab0aca04f1178463/SINDRI_STATUS.md)

**Preliminary.** With every surrounding bit correct, the flat
comparison favored changing correct bits 581 and 611 even on
noiseless faded audio. Bit 727 changed preference only with the
tested noise draw. Applying the exact synthetic fade to both
templates restored preference for truth in all three noisy cases.
This uses information the receiver does not have.

| Seed / bit | Floor | Intact noisy, flat | Fade noiseless, flat | Fade noisy, flat | Fade noisy, known |
|---|---:|---:|---:|---:|---:|
| 7740103 / 581 | 0.50 | −71.13 | +14.70 | +16.68 | −24.96 |
| 7740102 / 611 | 0.25 | −84.57 | +153.13 | +142.06 | −23.19 |
| 7740104 / 727 | 0.25 | −46.78 | −13.05 | +12.73 | −27.86 |
| Fresh 8800101 / 581 | 0.50 | −1095.63 | −669.69 | −628.31 | −376.46 |

Millions of squared PCM units, positive favors the wrong bit.
The same 49-tap training and scoring mask is used for both
models per seed. All fits were full rank. The original separate
mask gave the same signs. Intact noiseless and known-fade noiseless
controls all preferred truth. The disjoint payload retains the same
bit location and dip, yet lacks the false preference. The fade alone
is therefore insufficient to predict which payload fails. The three
selected [774](noise774-results.md) errors do not estimate incidence.

## Reproduction

Use [879 setup](context879-results.md#reproduction). Run the
[driver](envelope880.py) from the modem root.

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/envelope880.py "$B"
```

Each printed vector orders intact noiseless, intact noisy, faded
noiseless and faded noisy. Expect 591, 508, 511 and 591 scoring
windows respectively. Allow 0.01 million for the table. No decoder
edits, eligibility or release inference. Next restore the actual
stock errors around the three tested bits and challenge the known
envelope with the same controls. A residual false preference rules
out an envelope-only remedy even with perfect channel knowledge.
