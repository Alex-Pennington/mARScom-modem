# 963 · A shorter sign count would suppress an existing clean probe recovery

December 29 · Sindri · P0 I25 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/652fd0fd0762faca0b97f0ead92190ce222ea8ec/SINDRI_STATUS.md)

**Preliminary offline counterfactual. Reject.** On 9610101 the
first veto mask falls from 32 to zero (5/30 to 0/18). The next
peak at 24282 has metric .752278209 and precedes deadline 38013.
It currently yields a clean exact 512-bit probe recovery. Changing
the first clean flag alone makes [the existing busy check](https://github.com/Alex-Pennington/mARScom-modem/blob/7277795f3b98a300d80f2be224141048cc38aed0/third_party/m110b-appc/src/appc_rx.cpp#L1743-L1748)
skip this peak. This is one exposed recovery on twelve diagnostic
inputs, across 36 paired observations. No modified decoder ran.
A later alternative detection is outside this score.

Across four fresh Poor 27 dB controls, no first clean flags change.
Actual clean exact following results were off 1/4, direct 2/4 and
probes 3/4. Direct gains 9630102 and probes also gain 9630104
over off, with zero losses or wrong clean reports. All first bytes
were exact. On 9630101 the peak was inside busy with metric
.595135450 and an unclean predecessor, yet probes never reached
the following quality gate. Keep this question open separately.

## Reproduction

Follow [962](sign962-results.md#reproduction) retaining its output
as `$out`. Run from the repo root.

```sh
fresh=$(mktemp)
python3 -B tests/sindri/85/count963.py > "$fresh"
python3 -B tests/sindri/85/count963.py "$out" "$fresh"
```

[Scorer](count963.py) requires one probe per frame on these short
fixtures. Each tuple gives old mask, hypothetical mask, retained
disagreements and selected frames. Require all 48 seed and arm keys,
only 9610101 arm 1 marked True, and the fresh counts above.
No changes to the 49 protected recoveries or production policies.
