# 604hr · One correct word would repair a whole payload at its recorded endpoint

December 30, 2026 · Sindri · P0 I01 / R03 · Preliminary diagnostic

[Plan](veto604hq-results.md#next-check-604hr) · [Frozen draw](https://github.com/Alex-Pennington/mARScom-modem/blob/81ec28bc92aebbe459d578ec38940b6c388e7656/tests/wid0_integrity/draw604hr.py)
· [Analysis](joint604hr.py) · [Tests](test_joint604hr.py)

**On 4805684 the proposed word corrects all 19 wrong payload
bits if the endpoint is held fixed.** On 4908586 gain disagrees
across views, so the joint test abstains and all 45 errors
remain. The four correct-word controls were singletons.
Only a receiver test with normal end-marker handling can
establish an actual gain.

## Six disjoint inputs

Exclude 331 documented seeds. Select one case per draw order
and stock stratum at −5 dB with a correctly located end marker.
Require the same unique leader in both views for both scores as
in [604hq](veto604hq-results.md). Keep stock on abstention.
Only for this accounting check, replace the ten hex digits
at offset 20 in the recorded payload. Leave all other bits fixed.

| Input | Stock stratum | Shared words | Correct votes | Joint | Word errors | Payload errors |
|---|---|---:|---:|---|---|---|
| 4805684 | Word 2 damaged | 35 | 734 | Correct | 19 → 0 | 19 → 0 |
| 4804745 | Damage elsewhere | 1 | 1536 | Correct | 0 → 0 | 6 → 6 |
| 4801625 | Exact | 1 | 1536 | Correct | 0 → 0 | 0 → 0 |
| 4908586 | Word 2 damaged | 36 | 0 | Abstain | 23 → 23 | 45 → 45 |
| 4903594 | Damage elsewhere | 1 | 1536 | Correct | 0 → 0 | 17 → 17 |
| 4905346 | Exact | 1 | 1536 | Correct | 0 → 0 | 0 → 0 |

No correct gain proposal lost. No joint wrong. The phase
score alone selected a 23-bit error on 4908586 by at least
0.052027 in both views. That exceeds the smaller winning lead
of 0.035374 for truth on 4805684. A more confident wrong choice
can arise when truth is absent. The two new inputs with damage
at the selected word provide little precision. These strata
were conditioned on known outcomes and do not estimate rates.

## Reproduction

Use [604hp setup](transfer604hp-results.md#reproduction).
All six stock reconstructions matched the checked export
including bytes and end markers. Require exact counts and
phase gaps within 1e−6. All 15 targeted tests passed.

~~~sh
python3 -B -m unittest test_joint604hr test_veto604hq test_transfer604hp test_phase604ho test_spectral604hd
python3 -B joint604hr.py
~~~

For selection and stock verification use this instead of the
last command with the [export](lineage603-results.md).

~~~sh
git grep -h -o -E '\b4[89][0-9]{5}\b' 81ec28b -- '*.py' '*.md' | sort -u > /tmp/seeds604hr
python3 -B joint604hr.py "$EXPORT_DIR" /tmp/seeds604hr
~~~

## Next check 604hs

Sindri · P0 I01 / R03. Implement a temporary offline receiver
arm for WID 0 Short. Only consider nonweak 40-bit blocks with
disagreeing initial and refined decisions outside the special
recovery branch. Preserve pending and weak handling. Require
the same unique joint leader on the original shared list and
retain stock on abstention. Apply at every eligible block
without reference, seed or word-index conditions. Scan for
EOM normally. First check both damaged inputs here and their
four controls against paired stock. Assess CPU, wall and RSS.
Require actual exact gain, no exact loss, new wrong, increased
bit errors, changed endpoint or altered fragment. Stop on a
decisive integrity failure. Before advancing require separate
disjoint weak, exact, noise and clean checks and cross-check the
implementation against proposal scoring.
