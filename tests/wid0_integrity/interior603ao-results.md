# 603ao · One interior payload word gives a false byte consensus

December 29 · Sindri · P0 I20 · Preliminary [negative control](decoy603an-results.md#next-check-603ao).

The [observer](interior603ao.py) evaluates all 256 final-byte
templates with the standard marker on every block of two signals.
On each preceding full block the observed receiver word matches the
transmitted payload. No marker occurs at the tested position there.
Subtract the unrestricted observed word's score from the best
marker-constrained fit and prediction separately.

| Seed | Interior words | Unique agreements | Both byte margins met | Largest fit gap | Largest prediction gap |
|---|---:|---:|---:|---:|---:|
| 4804461 | 6 | 0 | 0 | −0.10885942 | −0.10310953 |
| 4808248 | 4 | 1 | 0 | −0.11769483 | −0.12252463 |

On 4808248 block 2 the two scores agree under the false template
but trail the actual word by 0.19171538 and 0.23262081 respectively.
Both terminal byte leads reproduce [603am](byte603am-results.md)
and the scratch trial records are unchanged. No interior template
reached both frozen leads (0.009376469 and 0.007440090). That narrow
screen passes on ten correlated blocks with intact payloads. It
does not test damaged block specificity, null rejection or detection
at unknown offsets. Keep the marker and all delivery rules unchanged.

After [603af setup](restrict603af-results.md) require exact counts
and absolute score tolerance 0.000001.

~~~sh
python3 -B "$PYTHONPATH/interior603ao.py" "$PWD/wid0-exports" interior603ao restrict603af/probe
~~~

## Next check 603ap

Challenge the same conditional margins on disjoint damaged interior
words. Use the existing 603af paired panel, beginning with 4806902
and 4802289 from 603ad and the wrong full payload words of the
603af channel controls. Separate actual EOM from simulated early
markers. Require no false marker meeting both leads. Compare against
the received word as well as the transmitted word, preserving original
trial records. Stop on a false pass. No endpoint override.
