# 604at · The distinct-word rule makes no change on eight disjoint cases

December 30 · Sindri · P0 I01 / I03 / I04 · Preliminary [frozen holdout](echo604as-results.md#next-check-604at).
**Do not advance the rule.** It missed all four damaged words
and proposed zero changes, so the required repair failed. No
exact loss in the absence of a switch cannot demonstrate safety.
Keep the current recovery and endpoint protections.

| Origin / dB | Exact seed | Payload calls | Wrong seed | Damaged block | Stock errors | Union errors A / B |
|---|---:|---:|---:|---:|---:|---:|
| ARM64 −5 | 4803424 | 0 | 4805214 | 1 | 24 | 5 / 0 |
| ARM64 −3 | 4804290 | 1 | 4803830 | 9 | 19 | 18 / 22 |
| x86_64 −5 | 4906350 | 1 | 4906208 | 4 | 20 | 0 / 17 |
| x86_64 −3 | 4909003 | 0 | 4906082 | 5 | 9 | 6 / 0 |

All 16 normalized records matched the archive on local x86_64
using each origin's draw order. The [observer](hold604at.py)
found 11 stock recovery calls, nine inside payload. Four agreements
all matched an exact stock word. All four wrong words had disagreement.
One teacher supplied the right word on three, but which one varied.
On 4906350 block 9 refinement introduced 21 errors after an exact
first pass. Both union alternatives were wrong (24 and 17), and
stock recovery restored truth. The other two exact cases with
no payload call exercised the marker only.

The [archive check](residual604at.py) verifies disjointness and
every stock payload word. Each listed wrong case has only the
one damaged word. Each of the five correct [604ar](repair604ar-results.md)
suggestions also targeted the sole damaged word. The three retained
post hoc suggestions therefore cover all damaged bits on those
three discovery messages, but the holdout gives no replication.
No actual substitutions, endpoint changes or new pool results.

After [603bf setup](exposed603bf-results.md), require the table,
assertions and counts exactly.

~~~sh
python3 -B "$PYTHONPATH/hold604at.py" "$PWD/wid0-exports" exposed603bf/probe
python3 -B "$PYTHONPATH/residual604at.py" "$PWD/wid0-exports"
python3 -B -m unittest test_residual604at
~~~

## Next check 604au

I01 / I04, Sindri. Separate proposal availability from ranking on
the four disagreements above. Freeze the two union words and stock
before grading. Compare the existing guarded prediction score of
each at timing offsets −1, 0 and +1 against both alternatives. Keep
stock unless the same alternative strictly wins all three. Include
4906350 block 9 and 4804290 block 4 as exact repair controls.
Require original waveform and normalized output parity, all three
available repairs, abstention on 4803830 and zero exact changes.
This is selected failure analysis only. If rejected, isolate which
offset or shared ranking error rules it out. No rule for production.
