# 845 · Waiting longer fails to correct any of three target errors

December 29 · Sindri · P0 I22 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/cd2ab0e25430055c888b4b6d385223668e4a8d27/SINDRI_STATUS.md)

**Reject early commitment as the sole cause on 844.** In each stream
where bit 637 was wrong, a path carrying that wrong bit strictly beat
every path carrying its true value at all three horizons. Every deeper
decode introduced additional wrong positions on each replacement.
The four matched signal-bearing inputs were exact in both streams at
all depths. All original release decisions stand. No gate was changed
or scored again.

| Replacement stream | Gap at 35 / 36 / full | Errors at 35 / 36 / full | New at 36 / full |
|---|---|---|---|
| 8440101 stock | 20 / 20 / 89 | 47 / 45 / 47 | 1 / 5 |
| 8440101 gain | −73 / −73 / −118 | 37 / 33 / 41 | 1 / 11 |
| 8440102 stock | −23 / −75 / −88 | 46 / 47 / 46 | 4 / 8 |
| 8440102 gain | −32 / −32 / −22 | 37 / 38 / 37 | 1 / 1 |

Gap is half the minimum native cost with the wrong target minus half
the minimum with the correct target, allowing any final state. All
other bits are free. New positions compare each deeper arm to depth
35, inside the same rejected recording. Two paired seeds, no accepted
payload effect. The ideal [843](twins843-results.md) tie is insufficient
to predict decisions on these inputs.

## Reproduction

Use [844 logs](edge844-results.md#reproduction) and the
[843 compiler setup](twins843-results.md#reproduction). Run

```sh
python3 -B "$p/margin845.py" "$d/844" "$d/soft844"
```

The [checker](margin845.py) compares all 1,920 native payload bits
at 35 with independent decoding and checks constrained gap signs
against native decisions. Require the exact table. Next determine
whether the accepted 8370102 error also survives full history.
