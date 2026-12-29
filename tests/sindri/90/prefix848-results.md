# 848 · Original replay restores three missing markers before feed 12

December 29 · Sindri · P0 I22-O · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/7cf3b2c84707275148c4900d855d813304154135/SINDRI_STATUS.md)

**Keep the timing hypothesis, reject marker-only assurance.** The
unchanged original replay from [#99](report845.md) uses window 9 on
all three local overruns. It needs no soft input from feed 12 to
restore the marker at bit 1912 and every payload bit. All first
225 bytes, including record 9, remain unchanged. This is information
available before [record 10](caller847-results.md) on these signals.
It does not show that computation completes in time. Stock delivered
the original bytes. No new decoder or eligibility rule was tested.

| Case | Stock end / wrong payload bits | Replay after 11 feeds | After 12, same edit |
|---|---|---|---|
| fresh/0 step | absent / 58 | 1912 / 0 | 1912 / 0 |
| fresh/0 ramp | absent / 58 | 1912 / 0 | 1912 / 0 |
| fresh/13 step | absent / 40 | 1912 / 0 | 1912 / 0 |
| fresh/13 ramp | 1912 / 35 | 1912 / 35 | 1912 / 35 |
| Four intact and dip | 1912 / 0 | 1912 / 0 | 1912 / 0 |

Only the first disturbed signal passed stock. The 269-byte unmarked
control had no action, invented marker or decided prefix errors
(1946 then 2126 decisions, short of the full payload). The rejected
fresh/13 ramp still needs the separate terminal action. These are
selected local traces. The ARM decision stays failed. Challenge
intentional unmarked messages with the same phase step before drawing
any wider conclusion. A recovered marker inside actual payload would
be a false ending.

## Reproduction

Use the [847 setup](caller847-results.md#reproduction), then run

```sh
python3 -B "$p/prefix848.py" "$d/build846" "$d/build847"
```

The [check](prefix848.py) pins the original core, compares the
replay hash with the verified 846 log, blocks access to feed 12
on early returns and independently decodes edited and unedited
prefixes. Require the exact table and zero changes in records 0–9.
