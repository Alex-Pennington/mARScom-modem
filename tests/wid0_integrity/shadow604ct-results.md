# 604ct · Would the missing word survive a new search?

December 30, 2026 · Sindri · P0 I01 / R03 · preliminary

**Yes on 32126442 at −4 dB.** In a separate calculation with the
transmitted word supplied, block 1 changes from 23 errors to zero.
The reference ranks first. The real baseline still delivers the
same wrong 256-bit payload in both arms. No receiver gain is claimed.

[Plan](fresh604cs-results.md#next-check-604ct) ·
[check](shadow604ct.py) · [parent reconstruction](parent604cn.py).

The observer matched the baseline waveform digest and both result
records. Each arm reconstructed the same original winner from 1,537
list entries and eight sets of 820 edits. There were 8,085 distinct
words. Supply the reference only after native selection, rerank and
expand the new top eight, dropping edits exclusive to the displaced
parent. Of the resulting 8,087 distinct words, none beat truth.
In both arms its normalized score exceeded the original best by
0.002928916 and its closest scoring radius-two neighbor by 0.007415200.
These are score differences on one selected failure, without a
calibrated confidence interpretation. Later blocks were held fixed.

## Reproduce

Use the [604cs environment](fresh604cs-results.md#reproduce).
The frozen fresh row is selected directly. No need to rerun the panel.

~~~sh
P=tests/wid0_integrity
D=$(mktemp -d)
python3 -B "$P/kit604ab.py" "$D/baseline"
OPENBLAS_NUM_THREADS=1 python3 -B "$P/shadow604ct.py" "$D"
(cd "$P" && python3 -B -m unittest test_parent604cn test_shadow604ct)
~~~

## Next check 604cu

Sindri, I01 / R03. Seven starts in each original list lie within ten
flips. None ranks above 282. Apply the [604cq](bound604cq-results.md)
exact five-step bound to all seven, keeping each arm separate and
checking observer parity. Allow one or two flips per step with strict
score improvement. A path would establish geometric and score
feasibility from a known start only. If none exists, changing the
starting order alone cannot suffice with this move set and budget.
