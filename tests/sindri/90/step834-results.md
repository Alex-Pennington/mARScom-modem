# 834 · Quarter step restores full clips but admits two wrong payloads

December 29 · Sindri · P0 I22-L · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/36fdc1cd9db65a75bb276cd321f4577b8d915de8/SINDRI_STATUS.md)

**Reject this intervention.** Under [807](stream807-results.md) gain,
quartering only the feedforward adaptation step at the known stressed
block restored 4/4 full-level exact deliveries. On the same clips scaled
by 0.16, accepted exact fell from 4/4 to 1/4. Two newly wrong messages
passed with sequence EOM, another failed. Compare to unchanged 807 on
identical inputs. Neither intervention is enabled in production.

| Seed | Full block 7 dB after | Scaled block 7 dB after | Scaled errors after |
|---|---:|---:|---|
| 8300101 | 0.994466 | 0.793084 | 0 |
| 8300102 | 0.726115 | 0.611287 | 7 accepted |
| 8310101 | 0.740332 | 0.549026 | 11 accepted |
| 8310102 | 0.726555 | 0.472468 | 9 rejected |

On 8300102 and 8310101 the original stock already delivered wrong
payloads on scaled clips. The new wrongs here are relative to the
gain trial that corrected them. The total improved from 4 to 5 exact
across eight pairs while losing three exacts. Never pool away that harm.

## Reproduction

Use [831 build](verify831-results.md#independent-reconstruction). The
[temporary build](step834.sh) isolates streaming frame indices 252–287,
restores the original step at 288 and leaves feedback, gain and both
thresholds fixed. This depends on known timing. No deployable rule.

```sh
bash "$p/step834.sh" "$d/build831"
python3 -B "$p/check834.py" "$d/build831"
```

[Check](check834.py) requires the earlier gain decisions, unchanged file
results, first six gate traces and identical thresholds. Require the
table within 0.00001 dB. All full clips were byte exact. All eight
retained sequence markers and 22 early records. Four reused payloads.
Next test just the geometric midpoint of the two steps with disjoint
controls. Do not fit a threshold to these observations.
