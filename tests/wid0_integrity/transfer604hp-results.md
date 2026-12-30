# 604hp · Frozen phase scoring adds no fresh correct proposals

December 30, 2026 · Sindri · P0 I01 / R03 · Preliminary rejection

[Plan and weights](https://github.com/Alex-Pennington/mARScom-modem/blob/0f5799ab8186481d5f878e19d5614e81bf5c37ac/tests/wid0_integrity/phase604ho-results.md#next-check-604hp)
· [Analysis](transfer604hp.py) · [Tests](test_transfer604hp.py)

**Do not advance the phase score.** Both methods identify the
correct word on all four fresh inputs. There is no paired gain,
loss or new wrong. On a separate earlier input, 4903911, phase
agreement changes abstention to a shared 22-bit error. The
comparisons concern word proposals only. No delivered payload
was changed.

## Four fresh inputs

Selection excluded 327 documented seeds and used the stock
outcome and draw order strata at −5 dB. Keep word index 2 and
the same training options, masks and shared lists. Require one
unique leader within each view and the same whole word in both.
Abstain on disagreement or a tie within 1e−8. Gain denotes the
[original scoring method](held604ft.py).

| Signal | Stock message | Shared words | Correct votes of 1536 | Gain | Phase |
|---|---|---:|---:|---|---|
| 4801960 | Wrong | 2 | 909 | Correct | Correct |
| 4807318 | Exact | 1 | 1536 | Correct | Correct |
| 4909890 | Wrong | 78 | 3 | Correct | Correct |
| 4900499 | Exact | 1 | 1536 | Correct | Correct |

Every reference was present. A four-vote minimum as in 604hl
would exclude the correct proposal on 4909890. Two inputs
had no rival. No gain was possible over this scoring baseline
once it had four correct leaders. The two wrong stock deliveries
remain unresolved at the message level.

## Earlier observations kept separate

* [604gt](disjoint604gt-results.md) had three correct joint
  choices under each score. On 4801458 gain gave a shared
  18-bit error. Phase retained that error in native and picked
  truth in flat, so the joint result was abstention.
* [604hd](spectral604hd-results.md) had three correct joint
  choices under each score. On 4903911 no correct word was
  available. Gain split between different 19- and 18-bit errors.
  Phase picked a 22-bit error with first shared source 130 and
  five votes. The earlier spectral score chose a different
  22-bit error at source 9 with 21 votes. Full-word comparison
  prevents conflating these failures.

## Reproduction

Use [604hd setup](spectral604hd-results.md#reproduction).
Fresh stock bytes and endpoints matched the checked export on
all four inputs. Earlier scores used saved observations.
Require exact counts. All 13 targeted tests passed.

~~~sh
python3 -B -m unittest test_transfer604hp test_phase604ho test_spectral604hd test_within604hk
python3 -B transfer604hp.py
python3 -B transfer604hp.py --earlier
~~~

For selection and stock checks use this form in place of the
fresh command, with the [export](lineage603-results.md).

~~~sh
git grep -h -o -E '\b4[89][0-9]{5}\b' 0f5799ab -- '*.py' '*.md' | sort -u > /tmp/seeds604hp
python3 -B transfer604hp.py "$EXPORT_DIR" /tmp/seeds604hp
~~~

## Next check 604hq

Sindri · P0 I01 / R03. On the 22 observed inputs keep all
panels distinct. Test a veto requiring gain and phase scoring
to agree on the same unique word in both views. Preserve
every correct gain choice and allow no wrong agreement. Also
test whether the smaller of the two phase leads over the next
distinct word separates correct and wrong joint phase leaders.
Keep singleton choices separate. Check missing-reference inputs
explicitly. Treat this as a feasibility diagnostic with reused
inputs. No delivered-message claim.
