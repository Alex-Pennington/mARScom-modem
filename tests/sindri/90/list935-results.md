# 935 · The missing 9240101 payload is the unique second-best prefix

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/0e9fa99db18548bcd03e7ad1f31cd4f8021071ae/SINDRI_STATUS.md)

**Preliminary coverage only.** The emitted and final words in
[929](support929-results.md) both miss the correct 9240101 payload.
The second-lowest cost path contains it. Truth is uniquely first on
the other eleven captures. This comparison uses reference bytes
only after constructing the lists. It provides no rule for choosing
between the cheapest word and a rival.

| Input | Truth rank | Retained | Best minus truth | Eighth minus truth |
|---|---:|---:|---:|---:|
| 9240101 noise | 2 | 9 | −98 | 380 |
| 9240102 noise | 1 | 8 | 0 | 402 |
| 8080114 long noise | 1 | 8 | 0 | 306 |
| 8080114 short noise | 1 | 8 | 0 | 352 |
| 9340101 noise | 1 | 9 | 0 | 762 |
| 9340102 noise | 1 | 8 | 0 | 348 |
| Each of six intact cuts | 1 | 16 | 0 | 1016 |

From state zero, keep the eight cheapest histories per state and
all ties at eighth place. A discarded history has at least eight
strictly cheaper histories with the same possible suffixes.
Combine across unrestricted end states at 1920 bits. Re-encoding
verified all 146 distinct-within-list scores, and every minimum
matched the independent [929](support929-results.md) path cost.
No marker or flush cost. The two 8080114 cuts depend on one
recording per condition. Five payload seeds total, including two
selected failures. No extra native trials or changes to delivery.

Next test full-record waveform residual on the cheapest two paths
including second-place ties. A false preference or tie against truth
on any control vetoes this ranking even under matched alignment.

## Reproduction

Use [929](support929-results.md#reproduction) and
[934](coverage934-results.md#reproduction) temporary inputs. Run
from modem root with Python 3.12.16.

```sh
python3 -B tests/sindri/90/list935.py "$FRESH" "$CACHE" "$SHORT" "$PAIRS"
```

Require [driver](list935.py) exit zero and exact table. The first
two integers are the first and last ranks at truth cost. Both
must equal the rank shown. A missing upper rank means the correct
word fell outside the retained set.
