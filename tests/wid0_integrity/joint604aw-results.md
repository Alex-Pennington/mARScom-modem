# 604aw · Two selected repairs, no fresh switches

December 30 · Sindri · P0 I01 / I04 · Preliminary [frozen screen](challenge604av-results.md#next-check-604aw).
**Stop here.** The scratch decoder repaired both selected messages.
On 12 fresh pairs the rule never switched, so it missed the required
fresh gain. No ARM qualification. Keep current recovery and endpoints.
Do not extend this panel.

[Implementation and grader](joint604aw.py) replace the experimental
veto with one comparison at each stock recovery, including markers.
Both union alternatives must compete with stock and each other.
An alternative wins only by strictly beating every different word
on fit and on all three guarded predictions. Otherwise keep stock.
Same waveform within each pair. Local x86_64, factor 2, alternating
arm order. No production edit.

| Selected seed | Stock → trial | EOM bit both | Calls per arm | Switches |
|---|---|---:|---:|---:|
| 4803156 | Wrong → exact | 160 | 1 | 1 |
| 4904881 | Wrong → exact | 440 | 2 | 1 |
| 4802302 | Same wrong | 400 | 2 | 0 |
| 4905275 | Same wrong | 160 | 2 | 0 |
| 4802051 | Exact | 360 | 3 | 0 |
| 4906577 | Exact | 440 | 2 | 0 |
| 4806902 | Exact | 136 | 1 | 0 |

All selected stock records match the normalized archive. These are
development cases. No independent confidence interval for benefit.

| Fresh stratum | Exact both | Missing both | Wrong either | Recovery calls per arm |
|---|---:|---:|---:|---:|
| Weak dual | 2 | 6 | 0 | 2 |
| Strong dual | 2 | 0 | 0 | 0 |
| Filtered null | 0 | 2 | 0 | 0 |

Fresh 30128338 remained incomplete despite one call. 30128354
was exact at 440 bits with one call. 30128362 was exact at 480
without a call. Strong controls 30128369 and 30128382 ended at
320 and 360. All fresh endpoints and bytes matched, even incomplete
outputs. Zero fresh wrong deliveries left no observed target to repair.
Shared process peak 25,984 KiB. Summed receiver CPU seconds for
stock / trial were 15.143 / 15.129 selected and 17.201 / 18.035 fresh.
Single run, descriptive only.

Use [603 setup through order523](lineage603-results.md#reproduction)
and a new scratch output directory. Require exact outcomes and counts.
Cost is platform dependent.

~~~sh
python3 -B "$PYTHONPATH/joint604aw.py" "$PWD/wid0-exports" joint604aw
python3 -B -m unittest test_joint604aw test_fresh603ag
~~~

## Next check 604ax

I01 / I04, Sindri. Diagnose proposal absence on 4803830 / 9,
4802302 / 4 and 4905275 / 1. Capture correlations for these
blocks and controls 4803156 / 1, 4904881 / 0, 4906350 / 9.
Require stock parity and exact reconstruction of both existing
proposals. Test the stock word as a third training source offline.
Require a newly exact word on a previously uncovered block, retention
of exact stock on the adverse control and separate reference-label
diagnosis to distinguish training failure from observation failure.
No substitution or new panel.
