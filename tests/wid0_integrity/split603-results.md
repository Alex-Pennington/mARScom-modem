# 603 · Isolating simultaneous overwrite vetoes

December 29 · Sindri · P0 W39 / I20 / I03. Preliminary interventions
on export-matched local reproductions. No deployable selection rule.

On ARM seed 4802289 the endpoint agrees but the two predictive vetoes
act in opposite directions. [Split test](split603.py) applies neither,
either or both on identical replay audio. Require normalized outputs
to match the export with both and stock with neither. Verify unchanged
proposal traces, endpoints, truth and waveform before comparing errors.
Block indices start at zero.

| Veto applied | Block 0 errors | Block 4 errors | Delivery |
|---|---:|---:|---|
| Neither | 0 | 25 | Wrong |
| First | 20 | 25 | Wrong |
| Second | 0 | 0 | Exact |
| Both | 20 | 0 | Wrong |

The changed bit sets are disjoint and their union exactly reconstructs
the two-veto result. This rules out a necessary interaction in this
case. Choosing the second alone uses hindsight and earns no gain.
Same-cell control 4801641 stayed exact throughout. On the first other
two-veto changed ARM pair 4802302 the two changes also separated.
Block 4 improved 23→13 errors and block 9 improved 20→17. All four
combinations remained wrong.

The local held-out margins at timing −1/0/+1 for the harmful veto
were −0.00818/−0.00251/+0.00764 and for the helpful veto were
−0.03658/−0.05135/−0.06040. [Sign check](sign603.py) tried to
falsify requiring all three margins to favor a veto on the first two
single-proposal W→E gains per platform, excluding the x86 pilot.
4800165, 4800201, 4900038 and 4900074 matched their normalized outputs
and all four retained negative margins at each timing. These selected
cases cannot establish transfer or a fresh gain. No preliminary
candidate screen has passed for this diagnostic.

**Reject unanimity.** Check the opposite end of each qualifying list,
up to four highest IDs per architecture, stopping on the first loss.
The four ARM and first two x86 checks agreed. The seventh disjoint
check, x86 4909383, reproduced a single W→E repair with margins
−0.038942, −0.010372, +0.003160. Unanimity would keep the wrong stock
payload. No eighth run. These are disjoint selected gains from the
existing pool, not independent new transmissions. Equal averaging also
fails the original safety test. The three margins for harmful veto 0
on 4802289 sum to −0.003054 and would still veto the exact word.

Next compare relative path delay against the best common fit from
neighboring unmodified words, with neither proposed word in the fit.
Require separation of harmful 4802289 block 0 from helpful block 4
and preservation of 4909383 and 4806902 before new tests.
Before any promotion require full blind decisions on new paired
cases with a fresh exact gain, preservation of stock and prior repairs,
no new or changed wrongs, no lost exacts and no noise deliveries.
Keep the frozen endpoint study rejected and separate from 603h.

## Reproduction

After the [export and draw setup](lineage603-results.md#reproduction)
in private scratch with the same environment, run once

```sh
python3 -B "$PYTHONPATH/split603.py" "$PWD/wid0-exports"
python3 -B "$PYTHONPATH/sign603.py" "$PWD/wid0-exports"
python3 -B "$PYTHONPATH/sign603.py" "$PWD/wid0-exports" tail
```

Only aggregate comparisons and deterministic code belong in Git.
