# WID 0 SHORT — agreement can select a wrong word or pure noise

**Decision.** Keep factor 2, native recovery and the second weak-block stop. Reject four-way agreement alone, majority voting and the outer-only training alternative. Retain the 539 score-deletion veto for research. It stopped both observed false agreements. These are conditional word experiments. No delivery gain, fleet verification or safety rate follows from them.

## Unobserved block at the second weak stop

Start from [767e2ba](recovery539-results.md). [Shadow probe](shadow540.py) copied the first and refined calculations inside the weak stop at 5370505 B3 after the earlier verified B2 diagnostic replacement. It did not advance position, commit pending bits or execute a B3 patch. Checked regenerated audio SHA-256, stock and resumed B0–2 grid bytes, complete stock result, unchanged pending vector, output bits and endpoint, and clean plus noise against all three grid timings within 1e-12. Still missing with two committed blocks, 40 bits pending, B3 quality 0.232213437641, alternate boundary true, lag 9 samples. This is a shadow of a missing message.

[Archive audit](consensus540.py) saved the six two-survivor lists, native passes, losses and frozen decision before reading references. All five are full 40-bit words. Columns give first and refined errors, candidate count, how many of six projected lists admitted truth, then winning errors in native radius 3, native 5, aligned passband 3 and aligned passband 5. Every case abstained.

| Seed and block | Pass errors | Union | Lists | Winning errors |
|---|---|---:|---:|---|
| 5370505 B3 | 28 / 24 | 457 | 5 | 6 / 0 / 0 / 0 |
| 5370503 B4 | 14 / 18 | 433 | 0 | 17 / 21 / 21 / 19 |
| 5310204 B3 | 22 / 22 | 469 | 2 | 20 / 0 / 20 / 18 |
| 5370504 B9 | 22 / 19 | 475 | 5 | 18 / 18 / 18 / 0 |
| 5370506 B3 | 14 / 20 | 496 | 1 | 22 / 19 / 20 / 20 |

Three votes were correct on 5370505 but selected the same 18-error word on 5370504. The nearest union word on 5370503 B4 was seven bits wrong.

## Fresh innovations at fixed block entry

[First check](redraw540.py) frozen at 8d7eef7c7a99f07dbcb91d29e9c6cfb93444b5d0. [Paired controls](control540.py) frozen at bd60732e2e8bbd331584e6f8e9aeabbb1fc1ca4a. Freeze original preamble, delay estimate, payload, fade, prior blocks and receiver state at target entry. Replace matched-filter observations there using the complete burst with a new white-noise stream before filtering. Recompute within-block tracking, native proposals, eligible recovery and all six lists. Stop before committing. Same-noise replay matched every original target grid byte. Each new draw matched prior grids and the template bank. In paired controls the other arm retains just the same filtered noise at the target, with complex decomposition checked to 1e-11. It tests conditional abstention after lock, not a new noise-only acquisition.

| Block | Noise IDs inclusive | Correct accepted | Abstain | Truth absent |
|---|---|---:|---:|---:|
| 5370505 B3 | 5401001–04 | 3 | 1 | 1 |
| 5370503 B4 | 5402001–04 | 0 | 4 | 3 |
| 5370503 B3 control | 5403001–04 | 4 | 0 | 0 |
| 5370505 B3 | 5404001–04 | 4 | 0 | 0 |
| 5370503 B4 | 5405001–04 | 0 | 4 | 4 |
| Signal removed, paired | 5404001–04 and 5405001–04 | 0 | 8 | n/a |

Across 20 signal draws, 11 accepted correct words comprised five corrections of native final proposals (21, 10, 21, 12 and 23 errors) and six preserved correct proposals. Nine abstentions included all eight truth-absent unions. Zero incorrect guarded accepts. Only two fading histories and three block positions, all selected. No independent-channel rate estimate. Eight paired controls used 46.65 s elapsed, 17.30 s parent and 29.26 s child CPU, peak reported RSS 197632 KiB for each high-water mark, excluding compilation. This includes repeats of the original grid for verification and offline list analysis.

Two four-way false agreements occurred before the 539 deletion check. On 5402004 an absent-truth union of 441 chose a 24-error word. Minimum raw leads were 3.505, 7.107, 2.785 and 6.623 per thousand of center energy. Removing a single score at interval 5, 31 or 36 could overturn a win. On signal-removed 5405003, dropping interval 6 did the same. Each false winner appeared in only one native list, neither in the passband lists. All 11 correct accepts appeared in both families. Family support was exploratory on the first draws and redundant with deletion here.

[Training influence](influence540.py) reconstructed the center grid independently from known noise, checked every saved loss within 1e-7 and removed one interval at a time from both training and scoring at fixed lists. Checked worst margins by direct least squares. Veto indices became 5, 9, 22, 31 and 36 for 5402004 and 5, 6 for noise 5405003. Correct controls 5401004, 5404001, 5403001 and 5401003 survived. This leaves candidate generation unchanged.

## Which noise matters?

[Crossed observations](split540.py) compare the native radius-3 rival to truth, inserting truth only for explanation when absent. Positive values favor truth per thousand of noisy center energy. First letter denotes gain training and second denotes held-out observations, C clean and N noisy.

| Target | Rival errors | CC | CN | NC | NN |
|---|---:|---:|---:|---:|---:|
| 5370505 B3 original | 6 | 26.525 | 10.003 | 28.608 | −2.520 |
| B3 5401002 | 19 | 51.665 | 18.155 | 53.580 | −5.926 |
| 5370503 B4 original | 17 | 17.965 | −0.209 | 18.141 | −14.477 |
| B4 5402004 | 24 | 30.403 | 0.270 | 33.360 | −20.821 |

For the six-bit rival only joint noise reversed the comparison. Holding test samples fixed and [substituting training noise](donor540.py) favored truth on all eight other B3 draws (4.725 to 17.006). For the 24-bit rival it did so on just two of seven. Both rivals were selected on the original observed scores. Donor observations and clean samples are unavailable to the receiver. This shows sensitivity, not a proof of noise correlation or a viable correction.

[Outer-only fitting](ring540.py) retained three training intervals per flank beyond a two-interval exclusion. Two-template stable leads correctly selected 5370505 B3, but also accepted the 24-error rival with stable leads 2.173 and 1.076. It lost two of four correct controls. Reject it.

[Support audit](support540.py) checked 13 disputed full words in archived deliveries. Two on 5351501 had zero lag and stayed excluded. Ten had truth in all six lists, including both damaged words of 5350501. On exact 5390504 B3 all six omitted truth while the native passes had 10, 0 and 0 errors. Always keep native passes in competition. Require cross-family support only for a proposed change, never use absence to displace native output.

## Reproduction and next decision

Use the private setup and pinned simulator from [539](recovery539-results.md) including noise537, lock538, trace529 and mix535/2. AMD EPYC 9V74, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, g++ 14.2, C++17 -O2 -static -ffp-contract=off -pthread -DM110D_WALSH_FING_THR=2.0. Fresh draws use 9600 samples/s, −3 dB in 3000 Hz, 450–2550 Hz, equal 1 ms paths with 0.5 Hz Doppler, −75 Hz and −20 ppm. Fade seeds 5310054 and 5370358 respectively for 5370505 and 5370503. Reuse complete private stages. No raw data in Git.

```bash
set -e
umask 077
export OPENBLAS_NUM_THREADS=1
for step in shadow consensus redraw control influence split donor ring support omit
do
    python3 "$PYTHONPATH/${step}540.py" > "${step}540.private"
done
```

Probe SHA-256 in build order

- shadow540 f25d6e37b70285d070828d77fe6bb8381cca37fcbd050d3fdae7dde3effa26d5
- redraw540 07a03ced4524aa079c7d5278ab25929587ebf2c6820779e8b0ac3a5a8d28b5fc
- control540 77e18fbee63e4272052136f827593d5b3b3361ebe6a1ec45c8f70d28c2af3680

[Omitting one list](omit540.py) at fixed scores and retaining native passes gave 204 correlated deletions across 34 words (five archived disputes, 20 fresh signal draws, eight noise draws and 5390504 B3). All 11 accepted signal words survived all six deletions, as did the native-only exact 5390504 B3. One abstention became a wrong stable acceptance. On noise 5405003, dropping the native center list removed the sole source of the rival whose interval-6 deletion beat the winner by 0.158 per thousand. The winner appeared only on native late. A both-family change requirement would veto it. Removing native late on 5401003 would also veto a correct change under that requirement. Keep the full union. These omissions simulate lost candidates at fixed scores, not independent draws.

Next test the guarded full-union rule on existing deliveries only. In a private overlay on compact539.decide retain its eligibility, native metric veto and parser assertions. Require both projected families for any change, preserve a native-only winner and abstain on any dispute that fails the four predictors and deletion test. Verify the archived 5350501 repair and exact 5390504 and zero-lag 5351501 protections before freezing a disjoint, bounded end-to-end diagnostic with paired single and null controls. Require an independent-fade gain and reject any exact loss, new wrong delivery, worsened block, changed control or marker discrepancy. No extension on a failed screen. Preserve native veto, zero lag, pending, full-word, suffix and natural EOM protections.

[PR 37](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/37#issuecomment-8020588955), [issue 39](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/39#issuecomment-8020589229) and [34](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/34) unchanged from 539. Controller exports still unavailable here. Re-summing the published primary cells confirms the aggregate rejection of L only. Verify both private exports with pool_gate.py before inferring fleet behavior.
