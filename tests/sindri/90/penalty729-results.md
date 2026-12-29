# 729 · Weaker gain smoothing leaves a shared wrong decision

December 28 · Sindri · P0 I23 · Preliminary x86_64 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/65ba52c5cde3fde8e0b9f83c35f3def9ac0cac15/SINDRI_BACKLOG.md)

**Reject both lower penalties.** On 175 retained nonzero-floor
cases, independently fitting the gains with penalty 1 or 0 restored 85
of 88 damaged first blocks. Each left three one-bit errors. Both
damaged a previously intact symbol in a wrong block. All 87 native
exacts survived and no short tail changed. Each row uses the same
observations. These are retrospective estimates without receiver
integration, EOM recomputation or validation on new draws.

| Fit | Penalty | Wrong blocks / bits | Restored | Gained / lost vs 725 | New wrong symbols vs native | Wrong bits on 9 zero-floor cases |
|---|---:|---:|---:|---:|---:|---:|
| Independent | 4 | 14 / 62 | 74 | 0 / 0 | 0 | 431 |
| Independent | 1 | 3 / 3 | 85 | 12 / 1 | 1 | 365 |
| Independent | 0 | 3 / 3 | 85 | 13 / 2 | 1 | 360 |
| Common | 4 | 14 / 47 | 74 | 3 / 3 | 0 | 417 |
| Common | 1 | 5 / 5 | 83 | 12 / 3 | 0 | 365 |
| Common | 0 | 8 / 8 | 80 | 11 / 5 | 0 | 358 |

All nine zero-floor cases still failed each fit. The [paired comparison](penalty729.py)
changes only the coefficient of the squared step cost, keeping the .02
hard step, .001 unity penalty, .25–1.20 gain grid, .90 agreement rule
and two-thirds fixed-tap weight. Check [725](lower725-results.md)
traceback parity and the [728](common728-results.md) reference totals.

## Residual mechanisms

[Inspect the affected symbols](local729.py). The two independent fits
failed on different sets despite identical totals.

- **7200104, .70 at 133.** Both raw decisions were correct at 34.
  Under both weaker penalties the fixed-tap gain fell to .89, just
  outside the agreement rule. The normalized blend chose 35.
  At .90 dip floor on the same seed only penalty 0 failed at 133.
  Here the raw labels already differed and the fixed branch was right.
- **7240104, .30 at 88.** All six reported estimates chose 11 instead
  of 9. Even unanimous voting cannot resolve it. The normalized fixed
  branch alone at penalty 0 chose 9. The blend's correct-label squared
  distance margin was −.00150374.
- **7270104, late .30 at 109.** Only the independent zero-penalty
  estimate restored 38. Its fixed gain dropped to .31. At the centered
  .30 position 91 both weaker independent fits recovered 34, while the
  zero-penalty common fit still chose 42.

Next test whether the fixed branch's recovery at 88 survives comparison
with intact symbols across the same records. Check raw agreement
separately at 133. Preserve all gains and check for displaced errors
before any independent challenge. No receiver veto or Pi candidate.

## Reproduction

Use the six saved [728 inputs](common728-results.md#reproduction)
and the same Linux x86_64 environment. No new captures required.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1
p=tests/sindri/90
set -- . "$d/shadow719" "$d/hold720" "$d/blend722" "$d/hold723" "$d/hold724" "$d/shift727"
python3 -B "$p/penalty729.py" "$@"
python3 -B "$p/local729.py" "$@"
```

Require exact counts and margins within 0.000001. The six predictions
alternate independent and common with penalties 4, 1 and 0. The following
lines show penalty, both independent gains, normalized branch and blend
labels, agreement override and signed margin. Raw labels appear only
in the scratch diagnostic.
