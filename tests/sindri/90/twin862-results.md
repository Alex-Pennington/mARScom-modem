# 862 · A one-bit twin separates two ways to lose the marked message

December 29 · Sindri · P0 I22-O · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/249744f3b611c808f44609fb17bd137b4de96db2/SINDRI_STATUS.md)

**Fail the joint screen.** A correct end can stop the original
replay before repair. On 8620101 the 239-byte step retained EOM at
1912 but kept 35 wrong stream bits. Its unmarked twin reached window
9 and all 38 wrong bits cleared in replay. On 8620102 the marked
step lost EOM natively. The replay restored it and recovered both
prefixes. All four disturbed messages were rejected on file and
stream. No accepted gain, false ending or new error in replay.

| Step at +3770 ms | First / last bit contrast | Stock stream / file errors | Native stream bytes | Original replay errors |
|---|---|---|---:|---:|
| 8620101 marked | first | 35 / 37 | 239 | 35 |
| 8620101 unmarked | first | 38 / 38 | 270 | 0 |
| 8620102 marked | last | 47 / 46 | 270 | 0 |
| 8620102 unmarked | last | 56 / 56 | 270 | 0 |

Each pair shares the first 239 bytes and Gaussian draw at sigma 9000.
The longer payload continues with a one-bit neighbor of EOM and 26
zero bytes. Including encoder tails and padding, exactly one of 2160
input bits differs. Two seeds, no inference about first versus last
bit in general. All four intact controls were accepted exactly with
expected padding. Native stream marker status correct on 7/8 inputs,
original replay on 8/8. The latter got 7/8 intended payloads exact.

## Reproduction

Use the [850 builds](unmarked850-results.md#reproduction) and run

```sh
python3 -B "$p/twin862.py" "$d/build846" capture "$d/build847" > "$d/862"
python3 -B "$p/twin862.py" "$d/build846" "$d/862"
```

The [driver](twin862.py) checks generator inputs, independent online
bits, native gates, issued bytes and replay changes. Require the
table and overall False. Next apply the already frozen terminal
diagnostic and test whether marker retention alone explains the
miss. The [ARM study](report845.md) stays failed.
