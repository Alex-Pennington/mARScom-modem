# 961 · The skipped burst decodes cleanly in isolation but a second veto persists

December 29 · Sindri · P0 I25 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/61013941e4cc128d0c118e68a4c55e6f7bb0884c/SINDRI_STATUS.md)

**Preliminary.** On 9600104 the full receiver skips the peak
after an exact clean first payload. The same following audio with
960 samples of prior context gives 512 correct clean bits in each
arm. The peak stays five samples after the join. In contrast, on
fresh 9610102 the crop gives exact bytes but still fails the probe
sign check (2/11). Full probes also recover the exact bits internally
and withhold them. Neither result justifies relaxing the guard.

| Inputs | Full clean exact off / direct / probes | Cropped exact per arm | Cropped clean exact per arm |
|---|---|---|---|
| 9600101–104 controls | 1 / 1 / 3 of 4 | 4/4 | 4/4 |
| 9610101–104 fresh | 1 / 1 / 3 of 4 | 4/4 | 3/4 |

Fresh full probe gains over off are 9610101 and 9610103, no losses.
No wrong or extra clean reports. First payloads exact on all full
inputs. All 24 matched peak offsets agree within zero samples and
metrics within 0.000001. Cropping uses the known join, removes decoder
history and can change floating point values. No candidate or
inference about throughput. The [960](gate960-results.md) control
table now uses the following detection 24282 and first deadline 24218
on 9600101. The prior table indexed the wrong trace events.

## Reproduction

Use the [959 environment](busy959-results.md#reproduction) from
repo root with a fresh scratch path outside Git.

```sh
out=$(mktemp)
python3 -B tests/sindri/85/crop961.py > "$out"
PYTHONPATH=tests/sindri/85 python3 -B -c 'import crop961,json,sys; crop961.check(map(json.loads,open(sys.argv[1])))' "$out"
```

[Check](crop961.py) requires all decisions and sample offsets as
measured. Full records for the four controls match 960 exactly.
Next locate disagreements relative to the last decoded block.
