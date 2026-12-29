# 805 · Even eight paths miss truth on two of three fresh wrongs

December 29 · Sindri · P0 I22 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/7fe75b7ff325f631bfd879d4f6c99d253e56ca28/SINDRI_STATUS.md)

**Reject relying on a short list under unchanged metrics.** Even with
correct six-bit entry and exit states, the optimistic ranks on the
[803](fresh803-results.md) wrongs were 8, 100 and 30. Only the first
would fit. No way to select the correct payload is assumed.

| Seed | Minimum cost vs truth | Strictly cheaper paths | Other ties with truth |
|---|---:|---:|---:|
| 8030101 | −46 | 7 | 0 |
| 8030103 | −118 | 99 | 0 |
| 8030104 | −223 | 29 | 1 |
| 6700101 | −157 | 214 | 4 |
| 6760101 | −2 | 1 | 0 |
| 6770101 | −200 | 18 | 0 |
| 6750101 | −26 | 6 | 0 |
| 6750102 | −144 | 27 | 1 |
| 6760102 | −810 | 358880558 | 6570291 |
| 6840103 at 30k | −70 | 1 | 0 |
| 6840103 at 32k | −25 | 3 | 0 |

Truth is uniquely first on both [802](survivor802-results.md) wrongs
and all eight exact controls across the two groups. Four of the ten
[685](repeats685-results.md) selected wrongs exclude truth from the top
eight. The two 6840103 rows share a seed. Exclude the sparse crossing.
Rank measures a local obstacle, not a delivery rate or complexity bound
on other decoding methods.

[Counter](list805.py) tracks multiplicities by state and integer cost
relative to truth in bits 630–719. Drop a prefix only if even its cheapest
suffix exceeds zero total. Multiple rejoining excursions are allowed.
Thus 8030104 reaches −223 rather than the single −204 excursion.
A second state convention keeps eight lowest costs without bound pruning.
[Split check](split805.py) independently counts all prefix and suffix
metrics over 45 steps per side and matches opposite costs at common states.
Each side has 2^45 paths. Products use Python integers. All 21 counts
agreed exactly, including ties.

Use private logs from [685](repeats685-results.md#reproduction) and
[803](fresh803-results.md), Python 3.12.16 and NumPy 2.3.5.

```sh
python3 -B "$p/list805.py" "$d/685" "$d/803"
python3 -B "$p/split805.py" "$d/685" "$d/803"
```

Expect the integers above. The first script adds the eighth cost and
the second includes truth in its tie count. No output substitution.
