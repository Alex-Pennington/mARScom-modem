# 668 · D11US has a correct next-block marker with corrupt payload

December 28 · Sindri · P0 I21 · [Plan](https://github.com/Alex-Pennington/mARScom-modem/blob/b2422a3ef1faeeebd5cdd2644edf231b4840b06c/tests/sindri/90/noise668-plan.md) · [Driver and checks](noise668.py)

**Preliminary local result.** D11US lost two exacts and gained none
against matched clean input per path. Both noisy cases returned the
correct length with wrong bytes and EOM at exactly bit 1920. Reject
endpoint displacement alone. D12US also lost both exacts but reported
no EOM. Keep those extended buffers separate from wrong completions.

| Mode | Seed | EOM bit | Bytes | Wrong bits in first 240 bytes | First–last wrong byte | Blocks |
|---|---:|---:|---:|---:|---:|---:|
| D11US | 6680201 | 1920 | 240 | 27 | 89–179 | 2 |
| D11US | 6680202 | 1920 | 240 | 33 | 9–15 | 2 |
| D12US | 6680201 | absent | 320 | 990 | 0–239 | 1 |
| D12US | 6680202 | absent | 320 | 905 | 5–239 | 1 |

All four intact and four short controls per path were exact, with EOM
at 1920 and 960 respectively. Both receive paths agreed including
payload digests on all 12 inputs. Mode, interleaver, acquisition and WID
checksum matched throughout. Spans are zero-based bounds. The two 80-byte
overruns are counted independently of overlapping errors. No claim of
application acceptance or live timing. These are two fresh payload draws,
paired across modes, without a prevalence estimate or matched Pi receipts.

The [block dimensions](https://github.com/Alex-Pennington/mARScom-modem/blob/8441166b4dd64f29d19ceba52734959649945981/third_party/m110-modem/src/m110d/appd_tables.h#L179-L180)
place the 32-bit marker entirely in the second D11US block and in the
first D12US block. The [native scanner](https://github.com/Alex-Pennington/mARScom-modem/blob/8441166b4dd64f29d19ceba52734959649945981/third_party/m110-modem/src/m110d/appd_rx.h#L2140-L2154)
accepts a matching bit sequence independently of earlier payload quality.
Modulation and block structure both differ. These cases cannot identify
which difference matters. Next isolate noise in the two D11US frames
while holding the preamble, probes and waveform fixed. Require no new
wrong deliveries, extensions or losses before considering a candidate.

## Reproduce

Use the [656 environment and setup](shift656-results.md#reproduce) through
the pinned cluster checkout and job path. Use the stock 8441166 source
with the same observer. Only run the following for this study.

```sh
p=tests/sindri/90/noise668.py
python3 -B "$p" . "$job" > "$d/668.jsonl"
python3 -B "$p" --check "$d/668.jsonl"
```

Tested on Linux x86_64, Python 3.12.16, GCC 14.2. Compare integers exactly.
Noisy arms use the pinned Gaussian channel at 900 counts, seeded by
payload seed plus 9000000. All generated files stay outside Git.
