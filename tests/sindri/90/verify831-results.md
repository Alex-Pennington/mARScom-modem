# 831 · Full-level clipped inputs lose four exact deliveries under 150S gain

December 29 · Sindri · P0 I22-L · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/c21954b298423263776fc5eb867a54807ed75666/SINDRI_STATUS.md)

**Reject unrestricted doubling.** A separate local build of the
[submitted trial](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/100)
reproduced both [830 losses](level830-results.md) and lost both disjoint
controls. Stock accepted 4/4 full-level clips exactly. Trial decoded all
four payloads correctly but accepted 0/4. No new wrong accepts. The
loss is confined to the experimental stream path. No production changes.
Preserve all protections. The frozen ARM study remains separate and
does not test the full-level clipped inputs.

| Clip seed | Stock block 7 dB | Trial block 7 dB | Scaled stock errors | Scaled trial errors |
|---|---:|---:|---:|---:|
| 8300101 replay | 1.000064 | 0.041998 | 0 | 0 |
| 8300102 replay | 0.729226 | −0.192628 | 10 accepted | 0 |
| 8310101 new | 0.748228 | −0.231078 | 10 accepted | 0 |
| 8310102 new | 0.732210 | −0.163772 | 11 rejected | 0 |

Each full clip lost only record 7, before EOM was known. Its block
quality fell below 0.5 dB despite span quality above 19 dB against
1.5 required. In every case both paths retained the sequence marker,
all 22 records and identical paired file results. The scaled clips
went from 1/4 to 4/4 accepted exact. The two new payloads give two
paired losses on full clips (two-sided exact sign p = 0.5) and two
gains on their scaled versions. No population or native ARM inference.
The replay seeds count once, outside the disjoint test.

## Independent reconstruction

Linux x86_64, GCC 14.2, Python 3.12, Git, tar and Bash. Use the
[683 setup](reliability683-results.md#reproduction) including the 830
log outside Git. From the modem research checkout set cluster to a
local cluster checkout containing c52ef8c53ef426c29b9af692cec376eaae7230ea.
The [build](build831.sh) extracts modem 8441166 and uses only that
job's observer and compiler commands in a new directory.

```sh
bash "$p/build831.sh" "$cluster" "$d/build831"
python3 -B "$p/verify831.py" "$d/build831" "$d/830"
```

The [independent generator and checker](verify831.py) reconstructs
each noise draw and verifies original PCM, release flags and bytes
for both replay pairs. On every input it recomputes each pass flag
from the two gate measurements, checks completion, and compares
the two file decodes. Require exact counts and dB within 0.00001.
This is an offline test of the submitted code on additional signals,
outside the worker protocol. Next vary amplitude at fixed clipping
and reverse the scaled quantization independently.
