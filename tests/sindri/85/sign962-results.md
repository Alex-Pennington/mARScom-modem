# 962 · The selected block still fails after excluding late probe errors

December 29 · Sindri · P0 I25 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/c2a6294501f16706c74e15de989df4e2573d1e03/SINDRI_STATUS.md)

**Preliminary.** Reject the explanation that both disagreements
come from pass A continuing after the selected block. On 9610102
the 3200S disagreements are frames 4 and 10. With nine frames per
block the full 2/11 becomes 1/9. Both exceed 10%. On 9590104
frame 2 alone gives 1/9. On the clean 9600104 first burst both
errors fall beyond its two selected blocks (26 and 29 of 30).

The reverse risk appears on 9610101. The exact first payload fails
only probe signs. Errors on frames 19, 21, 26, 27 and 28 are all
outside the 18 selected frames. Counting only those 18 would clear
this veto. A clean predecessor can then suppress the following
clean exact assisted report. Check the paired consequence before
considering any change. No decoder changes or new gain.

## Reproduction

Use [959 setup](busy959-results.md#reproduction). From repo root

```sh
out=$(mktemp)
python3 -B tests/sindri/85/sign962.py > "$out"
PYTHONPATH=tests/sindri/85 python3 -B -c 'import json,sys,sign962
for line in open(sys.argv[1]):
    r=json.loads(line)
    print(r["seed"], r["arm"], list(sign962.summary(r)))' "$out"
```

[Summary](sign962.py) uses the final attempt after any counter
restart. It checks sign counts and returns start, selected frame
span, processed frames, total probes and one-based error frames.
Require the indices above and all 36 prior full observations
identical after stripping SIGN and SPAN. All matched [960](gate960-results.md)
and [961](crop961-results.md). These controls are paired diagnostic
replays with additional instrumentation. They add no independent inputs.
