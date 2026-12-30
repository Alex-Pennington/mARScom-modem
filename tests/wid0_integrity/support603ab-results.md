# 603ab · Fixed support brings both missing words into the list

December 29 · Sindri · P0 I20 · Preliminary [frozen comparison](center603aa-results.md#next-check-603ab).
In the second training pass use every rake finger admitted at least
once within the 40-symbol block for all targets. Keep phase reference,
gain radius, symbol timing and scoring fixed. Proposal labels come
from the pre-veto fit winner. Known labels serve only as an offline control.

| Seed | Native fingers per target | Native uses → union uses | Proposal first errors before → after | Truth fit rank before → after | Union fit winner errors |
|---|---|---|---|---|---:|
| 4907378 | 1–3 | 64 → 120 | 22 → 0 | absent → 1 | 0 |
| 4900245 | 1–2 | 52 → 80 | 19 → 0 | 1 → 1 | 0 |
| 4907717 | 1–2 | 41 → 80 | 1 → 0 | 2 → 2 | 5 |
| 4903381 | 1–5 | 75 → 280 | 21 → 21 | absent → 37 | 19 |

Pass for direct coverage on both damaging vetoes. No top-eight loss
on the partial repairs. Known labels gave union ranks 1, 1, 2 and 50
respectively. On 4907717 the trellis is exact while the fit winner is
wrong. On 4903381 neither wins correctly. Do not equate availability
with successful selection or change the receiver. These are selected
x86-origin words, without independent gains.

After [603q setup](truth603q-results.md#reproduction) run the
[observer](support603ab.py) in scratch. Require exact table, unchanged
603q observations and exact native rows from [603aa](center603aa-results.md).

```sh
python3 -B "$PYTHONPATH/support603ab.py" "$PWD/wid0-exports" support603ab
```

## Next check 603ac

Test the first closed path trained on the union from the pre-veto
winner, without any true labels. Only consider nonpositive prediction
margins. Require strict improvement in fit over the winner and in
prediction over the retained word. Compare stock, original prediction
and this trial at the same endpoint. Require both damaging words
repaired, neither partial repair worsened or changed to another wrong
payload, no lost exact or new wrong against either baseline, and no
changed endpoint. Include 4806902 (known exact loss), 4802289 (split
veto), 4909383 and disjoint fixed controls. Take the middle two
starting at floor(n/2) in each architecture's primary batch order
for single-proposal, single-veto, correct-length changed WEE and WWW.
IDs 4805531, 4805705, 4804540, 4804665, 4906068, 4906088, 4905275,
4905371. These are archived contrasts. No ARM eligibility without
fresh independent paired recovery and full integrity controls.
