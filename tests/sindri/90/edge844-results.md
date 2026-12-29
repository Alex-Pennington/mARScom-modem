# 844 · The predicted bit fails on real PCM inside a rejected record

December 29 · Sindri · P0 I22 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/a376af7cf82d1a3edc0ece44c2186afb71bc13d8/SINDRI_STATUS.md)

**Keep the release checks.** Bit 637 (block 7 offset 7, byte 79)
was wrong on three of four replacement stream decodes. Every erroneous
byte belonged to rejected record 7. Both messages were rejected in
both streams and the file harness despite EOM. All four signal-bearing
controls were accepted exactly on all three paths. No gain or loss in
accepted exact deliveries.

| Seed | File errors / bit 637 wrong | Stock | Gain | Stock / gain record 7 dB |
|---|---|---|---|---|
| 8440101 | 48 / no | 47 / no | 37 / yes | −0.1903 / −0.2061 |
| 8440102 | 47 / yes | 46 / yes | 37 / yes | −0.2996 / −0.2053 |

One replacement added a target error under gain even as total errors
fell. Noise supplied soft evidence where the [843 model](twins843-results.md)
assumed zero. Coincident positions cannot establish the same mechanism.
Two fresh payloads only, each with matched 0.16 clipped signal, rescaled
clean signal and noise replacement. The latter two match the first
interval's energy within 0.01%. Shift the 36-frame interval nine frames
late for the 27/9 split. No fallback or receiver change.

## Reproduction

Use [839 setup](split839-results.md#reproduction). Keep both logs local.

```sh
python3 -B "$p/edge844.py" capture "$d/build831" > "$d/844" 2> "$d/soft844"
python3 -B "$p/edge844.py" "$d/844" "$d/soft844"
```

The [checker](edge844.py) collects existing SOFT lines via an optional
[reader](verify831.py), checks every stream payload bit against independent
online decoding and checks failed records, controls and file parity.
Require exact counts and scores within 0.0001 dB. Next compare commitment
with longer history on exactly these soft inputs, without rerendering.
