# 603bm · The only qualifying stock change is six blocks too early

December 30 · Sindri · P0 I20 · Preliminary [archive check](last603bl-results.md#remaining-gap-603bm).
The [scan](strata603bm.py) verifies the two non-primary strata
against their planned inputs. Both architectures share the 144
bridge seeds and reference payloads. There are 720 distinct seeds.
Exact requires stock, prediction and endpoint-locked prediction
all exact. Eligible further requires a three- or four-byte residual
and the 603bi exclusions. Calls and changes count eligible records
with positive stock counters anywhere in the message.

| Origin | Stratum | Rows | Exact | Eligible | Calls | Changes |
|---|---|---:|---:|---:|---:|---:|
| ARM64 | Single | 288 | 125 | 55 | 1 | 0 |
| ARM64 | Bridge | 144 | 71 | 21 | 0 | 0 |
| x86_64 | Single | 288 | 133 | 55 | 2 | 1 |
| x86_64 | Bridge | 144 | 66 | 24 | 2 | 0 |

The native recovery gate uses estimated delay. A nominal single
path does not rule out a call. On 4910957 (−1 dB, four residual
bytes), local replay matched both normalized records. Both arms
entered and corrected block 0 alone. Block 6 contained the partial
ending. Refined and both training words there matched all payload
and marker bits. No stock repair of an eligible ending in either
stratum. Keep specificity open and stop scanning these controls.
Do not add these rows to the primary denominator.

After [603bf setup](exposed603bf-results.md) require the table,
one changed seed, then block 6, calls [0], changes [0] and three
zero distance pairs on both arms.

~~~sh
python3 -B "$PYTHONPATH/strata603bm.py" "$PWD/wid0-exports"
python3 -B - <<'PY'
from strata603bm import Path,image,MANIFEST,json
from exposed603bf import check
files = image(Path('wid0-exports'),MANIFEST)
rows = json.loads(files['39-x86_64/results/batch-0684.json'])[2]
r, = [r for r in rows if r[0][0]==4910957]
check(r,2,Path('exposed603bf/probe'))
PY
~~~

## Next check 603bn

Use fresh generator seeds outside the archive at the two exposed
[603bf settings](exposed603bf-results.md), keeping residual length
fixed by design. Freeze at most four per setting before decoding.
Require paired waveform parity, an actual exact partial stock repair
and zero marker-preserving false flags. Report no exposure separately
and stop on the fixed budget. No admission change.
