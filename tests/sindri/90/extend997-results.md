# 997 · Additional rivals rule out 17 more split choices

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/2dad35d12a048f07b7a474a122e7e018da55baa6/SINDRI_STATUS.md)

**Preliminary.** Of 113 open timing and split combinations in
[996](move996-results.md), 17 more admit strict integer exclusions
and none produced a verified fit. Preserve 96 unresolved cases.

| 9680101 delay | Paths before → after | Strict exclusions | Excluded second-segment starts | Remaining |
|---|---|---:|---|---:|
| zero | 20 → 36 | 40/89 | 648–686 and 691 | 49 |
| positive | 21 → 47 | 42/89 | 648–686 and 689–691 | 47 |

The augmented sets include paths found by minimizing the full
1920-bit cost for a proposed weighting at a previously uncovered
split. Each new rival is re-encoded and scored at all splits for
that recording. Search is capped at 20 proposals per split with
integer weights summing to 800 and outside 100. Strict negative
certificates apply to real weights with the same normalization.
Search limits, near ties and duplicate proposals do not count as
proof. No positive fit advanced to rolling or matched control
transfer. No receiver change.

## Reproduction

Use [993 setup](cone993-results.md#reproduction).

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/extend997.py "$HELD" "$REPEATS"
```

[Driver](extend997.py) requires the 996 initial counts. Require
the table and no fits under the tested solver. Next separate
failure of uniqueness from strictly better wrong paths on the
remaining cases, using exact nonpositive certificates.
