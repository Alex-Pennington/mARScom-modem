# 992 · No single repetition deletion clears the B rival

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/d81165d43eacfe49aaf9c5aee5316520cfb96b9c/SINDRI_STATUS.md)

**Preliminary.** Reject each fixed single deletion with or without
the sum clamp. Even allowing different choices by timing fails.
At zero and positive delay, B beats truth by at least 10 units
after every deletion. At negative delay dropping copy 2 favors
truth for both A and B. These are pairwise constraints only.

| 9680101 delay | Rival | Individual contributions 0–3 | Wide gaps dropping 0–3 | Clamped gaps dropping 0–3 |
|---|---|---|---|---|
| zero | A | 88,540,−70,−452 | 18,−434,176,558 | −40,−390,94,402 |
| positive | A | 80,538,−60,−436 | 42,−416,182,558 | −18,−368,102,406 |
| negative | A | 334,340,114,−362 | 92,86,312,788 | 92,86,312,788 |
| zero | B | −192,28,−92,54 | −10,−230,−110,−256 | −10,−200,−110,−256 |
| positive | B | −192,26,−86,50 | −10,−228,−116,−252 | −10,−194,−116,−252 |
| negative | B | −16,70,−130,64 | 4,−82,118,−76 | −2,−82,118,−76 |

Positive favors truth. All 48 corresponding 9680102 control
comparisons favor truth (minimum 842 wide and 754 clamped).
The timings reuse the same seeds. No payload gain or new EOM test.

## Reproduction

Reuse [990 captures](repeat990-results.md#reproduction).

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/drop992.py "$HELD" "$REPEATS"
```

[Driver](drop992.py) checks full cost differences and additive
identities before saturation. Require table, control minima and
two empty pass sets. Next test whether even a separate weighting
for each recording can protect every path within that recording,
extending the [cross-timing comparison](slots823-results.md).
