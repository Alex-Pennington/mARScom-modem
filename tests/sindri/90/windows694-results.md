# 694 · Sequential 300S replay through the marker

December 28 · Sindri · P0 I22 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/a5a385513d87a0a59d914c0f0190fd8239ea76cc/SINDRI_STATUS.md)

**Preliminary screen passed for ARM64 validation.** On four fresh
payloads the stock stream accepted nine exact and six wrong messages
and rejected one wrong. Holding acceptance fixed, shadow replay returned
exact payloads on all 15 accepted inputs and the rejected input. Six
paired wrong-to-exact transitions, no new wrongs, no exact losses.
All 16 marker positions remained 1920. No changes before committed
boundaries. This is an offline decoder experiment. The measured receiver
still delivered its stock output. No implementation gain or timing claim.

| Seed | Gaussian sigma | Delay | Step errors stream/file | Ramp errors stream/file |
|---|---:|---:|---:|---:|
| 6940101 | 900 | +150 ms | 35/25 | 40/41 |
| 6940102 | 900 | +175 ms | 66/54 | 32/23 |
| 6940103 | 9000 | +150 ms | 0/0 | 16/4 |
| 6940104 | 9000 | +175 ms | 48/48 rejected | 15/11 |

Stock returned 240 bytes with sequence EOM on all inputs. All four
intact and four dip controls passed exactly on both paths. No action
on those eight. The 103 step had two trial intervals but changed no
decisions and retained its original state. File was not modified.
The stream had 252 erroneous bits before replay including 48 on the
reject. The latter changed 47 at the initial intervention, with one
further difference downstream. Four payloads share related interventions.
Do not infer population rates from the 16 arms.

The [observer](windows694.py) checks every coded sum against the
native input. The [shadow](check694.py) verifies 2,126 native decisions
before scoring. It replays windows 0–1 through 9–10 sequentially using
the [693 shortest tie](ties693-results.md), then reads the final block.
Only computed state persists. It skips edits that change prior bytes
or no decisions. A first marker at any other position fails the screen.
No truth enters selection. The fixed 240-byte extent, synthetic turns,
unmeasured resource cost, other message lengths, low-SNR false actions
and live integration remain limitations. No change to stock or defaults.

## Reproduction

Use [692 setup](noise692-results.md#reproduction) with pinned
8441166b4dd64f29d19ceba52734959649945981, Python 3.12 and GCC 14.2
on x86_64. Keep outputs outside Git.

```sh
python3 -B "$p/windows694.py" . "$job" > "$d/694"
python3 -B "$p/check694.py" "$d/694"
```

Expect the table above. Each action records window, interval, signed
cost, changed bits and prior changes. Subsequent fields give stock,
shadow and introduced errors, wrong passing records, marker bit,
stock stream and file acceptance and file errors. Require zero new
errors, false markers, wrong releases, prior modifications or valid
losses. Replicate on Pi with independent seeds and paired controls
before considering integration.
