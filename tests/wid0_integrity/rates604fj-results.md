# 604fj · The simulator rate leaves four disjoint deliveries unchanged

December 30 · Sindri · P0 I01 / R05 · preliminary diagnostic

[Scope](clock604fi-results.md#next-check-604fj) · [Replay](rates604fj.py)
· [Tests](test_choices604fj.py) · [Archive lineage](lineage603-results.md)

**No change in returned bytes or EOM on any of four signals.**
Two exact pairs stay exact. Two wrong pairs stay wrong. There
are zero exact gains, losses, changed wrongs or newly wrong
deliveries. The previous 13-bit adverse case on 4805360 stands.
Knowing the simulated rate is not a practical receiver method.

| Seed | Fitted → forced ppm | Word 9 quality before → after | Both EOM positions | Payload errors in both |
|---|---:|---:|---:|---|
| 4805188 | −28.3870 → +20 | 0.270374 → 0.261423 | 464 | 17 in word 9 |
| 4805350 | 0 → +20 | 0.483507 → 0.483464 | 456 | 0 |
| 4905515 | −9.6616 → −20 | 0.252897 → 0.253147 | 432 | 8 in word 8 and 23 in word 9 |
| 4906171 | +41.3314 → −20 | 0.397199 → 0.395522 | 432 | 0 |

Original stock bytes and endpoints match all four archive records.
The waveform, fitted frequency, payload anchor within 1e−9 sample
and flat control match within each pair. Different seeds are
separate observations. The second wrong and exact seeds have
different relative powers and passbands. No between-group effect
or population frequency is estimated.

Use original −5 dB / 0.5 ms primary inputs with at least 400
payload bits, stock at the correct end and no stock recovery.
Exclude previous seed mentions in the research directory at
b49f0164, pilot and shared cases. Per generator order, select a
three-arm wrong input with damaged word 9 and a three-arm exact
input, preferring a matching channel and then nearest length.
The script specifies tie breaking and public generator arguments.
The +6 dB selector in [604fe](masks604fe-results.md) refers to
relative path power. Its label was corrected without changing
the selection or the results. All replays are local x86_64.

## Reproduce

Use the [604fa environment](trace604fa-results.md#reproduce).
From tests/wid0_integrity require exact discrete results, ppm
within 0.0001 and quality within 0.000002. Public seeds suffice.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B rates604fj.py
python3 -B -m unittest test_choices604fj
~~~

To check the selection and original outputs against the verified
[public export](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/39#issuecomment-8197733960),
pass the extracted root and a temporary list of prior seed mentions.

~~~sh
seen=$(mktemp)
git grep -h -o -E '\b4[89][0-9]{5}\b' b49f0164 -- '*.py' '*.md' | sort -u > "$seen"
OPENBLAS_NUM_THREADS=1 python3 -B rates604fj.py "$EXPORT_ROOT" "$seen"
~~~

## Next check 604fk

Keep these four cases for [native path exposure](choices604fj-results.md#next-check-604fk).
If the specific fingers fail to explain the original errors,
measure which side fingers are actually selected on each damaged
word and its exact control. Test whether selecting a finger only
after the current power update contributes to the error. Keep
gains, losses, newly wrong and changed wrongs separate.
