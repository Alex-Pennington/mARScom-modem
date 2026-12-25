# WID 0 SHORT • when a correct word is missing or overwritten

**Decision, December 25, 2026.** Keep factor 2, native recovery and the weak-block stops. The guarded proposal repaired a fresh 344-bit message. A second disjoint check yielded zero gains. Close both checks. Reject changing the final score to the passband fit, undoing isolated overwrites as a general fix, and substituting quartic training throughout. Continue investigating candidate admission and held-out scoring independently.

## Delivered messages and controls

[Guarded proposal](guarded541.py) starts from [540](consensus540-results.md) at eeaece4f9b1810e26ada343f50b98a9e76566ed5. It retains the compact539 parser and eligibility for one or two adjacent disputed full interior words with nonzero delay. It includes all native proposals plus six projected lists, requires four held-out predictors to agree after the single-interval deletion test, and requires both projection families to support changes. Every changed word must also beat every other native pass under the native metric. The replay checks the whole payload, suffix, marker, endpoint and counters. Archived 5350501 B4–5 lost all 53 errors, exact 5390504 stayed exact and 5351501 retained the zero-lag veto.

| Frozen check | Fresh dual channels, in order | Stock → tested arm | Single and noise | Wall / CPU seconds / peak KiB |
| --- | --- | --- | --- | --- |
| [Guarded](pilot541.py) at 31cc08a9c731475c1dd73c960bdee915203c4d05 | 5410149, 5410236, 5410085, 5410134, 5410229, 5410232 | WE MM MM MM EE EE | EE MM | 21.69 / 21.69 / 173328 |
| [Weak stop](holdout541.py) at 0cbf963d00d4fc2e831fdd370f987790b99585b1 | 5411101, 5411110, 5411137, 5411102 | WW EE WW EE | EE MM | 13.59 / 13.59 / 93424 |
| [Paired](paired542.py) at 43f91582eb4c9878dfe560ed99951c3923869b20 | 5420057, 5420152, 5420187, 5420028, 5420077, 5420180 | MM EE MM MM WW MM for each of guarded and shortlist | EE MM | 18.98 / 19.93 / 173532 |

E means exact, W wrong and M missing. Both characters compare the same input. The first check had one gain, zero new wrongs, exact losses or worsened blocks. Neither subsequent check edited a message. The stop check contained zero eligible stops. Shortlist lacked a qualifying overwrite in the last check. Preserve all abstentions and count each shared stock input once. These are selected diagnostic fades. CPU combines parent and child time including probes and replay. Peak is the larger process high-water mark. The last CPU total includes envelope preparation. These timings cannot estimate single-pass cost.

[Attribution](attribution541.py) on 5410501 B4 showed 15, 18 and 5 bit errors on first, refined and final passes. None of the 1,537 native parents came within two flips of truth. All six projected lists and the wide bank contained it. The minimum deletion margin was 2.198 per thousand. The older compact proposal also selected it. The gain is relative to stock.

[Pending](pending541.py) and [adjacent replay](adjacent541.py) explain the three misses after the first screen. Correcting 5410502 B3 exposed 26 errors at B4 despite natural EOM at 344. Correcting both reached exact with identical grids and counters. B2 was also disputed. A single edit reached 256 exact on 5410503 and 472 exact on 5410504, the latter with a B3 dispute. Only 5410503 qualified under the subsequent [stop rule](stop541.py). The [post hoc audit](audit541.py) of stop-check captures repaired six errors at 5411501 B8 under the delivered-message rule. Exclude all these retrospective repairs from frozen gains.

## Expansion can destroy agreement

On 5411503 B5 both first and refined passes were correct. [Native instrumentation](cutoff541.py) verified the same grids, banks and outputs at the eight-parent cutoff. The only parent within two flips of the 16-error winner ranked eighth in the standard search and tenth in the wider one. Both searches were exact before that parent entered and wrong afterward. The wider search happened to exclude it at eight.

[Fixed pair](rival541.py) showed an 80.058 nat advantage for truth at the exact simulated channel before filtering. On the locked receiver the native best-of-three margin was −0.4323 per thousand. Holding timing fixed and matching the filter changed it to +7.7515. Changing only delay from −18 to −18.75 samples gave +0.1472. A third, 22-error rival beat truth by 0.1099 per thousand after deleting interval 29 in one predictor. The guarded rule abstained.

[Fresh noise](timing541.py) improved the matched-filter margin on 29/32 fixed pairs. Both scores favored truth on all 32. [Complete bank replay](banks541.py) checked native parent scores and winners against C++ and spot-checked the Gram calculation against least squares. Changing the final score alone fixed 5411503 but worsened 5410501 B4 from 5 to 17 errors on the native bank and changed the wide 4806902 B2 winner from exact to 22 errors. Reordering the shortlist alone fixed 5411503 and preserved both exact B2 winners. [Restricted rollback](shortlist542.py) restored the 328-bit message in retrospective parser replay. It requires one isolated overwrite of agreeing passes, agreement with the wide winner and agreement after reordering the native parents. The local 4806902 replay stayed exact through abstention on separated disputes. It is a local reconstruction, independent of the private fleet receipts.

## The remaining 472-bit wrong delivery

[5420505 B1](missing542.py) at −5 dB, 2 ms and equal power had 22, 26 and 21 errors. B10 went from six errors to exact. These separated disputes prevented an edit. The nearest native and wide parents were 11 and eight bits away. Raising projected survivors per starting state from two to 24 increased the union from 366 to 3,822 and still omitted truth. Injecting the label only for diagnosis gave ranks 7, 2, 4 and 2 at width 24 under native and aligned radii 3 and 5. Admission alone cannot fix this case.

[Exact synthetic channel](channel542.py) held scale, fade, payload and receiver coordinates fixed. It regenerated the captured audio digest and checked one full alternative against the linear symbol expansion. With the labelled reference added, it ranked first among 3,823 words before filtering and on the locked grid, originally and on eight fresh innovations 5422001–08. Rebuilding additive lists from the exact symbol responses also recovered it on every draw at width two. This uses privileged channel information.

[Neighbor training](bracket542.py) used the closest ten Walsh intervals from each agreeing adjacent word. On the original, center common training selected a 19-error word, neighbors alone 21 and combined training 24. On matched innovations 5423001–08, center common won 5/8 and both neighbor methods 0/8. The flanking observations stayed fixed. [Phase and model order](phase542.py) found that even fitting the known word to the clean signal left 24.814% residual energy with quadratic gains at zero shift. Quartic gains reduced this to 1.692%. Receiver-only quartic training recovered the original word at all four shifts and won 7/8 at zero shift. Moving phase alone failed at all three independent shift estimates.

[Fresh conditional screen](order542.py) frozen at 6a203b834ad972c236bf6995c092fc3de0150077 tested eight new innovations each from 5424001, 5424021, 5424041 and 5424061. Quadratic versus quartic correct center winners were 8/8 versus 8/8 on 5420505 B1, 8/8 versus 7/8 on 5420502 B5, 7/8 versus 7/8 on 4806902 B2 and 7/8 versus 5/8 on 5411503 B5. Zero gains and three new incorrect words reject wholesale substitution. The combined lists admitted truth on original B1 but the predictors disagreed. They also abstained on a locked noise-only grid. These are conditional word counts, separate from payload outcomes.

[Competing words](rivals542.py) on the five nontrivial paired draws regenerated both sets of six lists at width two. Archived pass words were excluded from these fresh lists. On 5424023 all four predictors recovered truth and passed deletion, minimum lead 0.1848 per thousand. On 5424047 both center fits chose the same 17-error word despite truth being listed. Both radius-three fits chose a 17-error word, both radius-five fits chose truth, and only the aligned radius-five fit was deletion-stable. On 5424064 and 5424066 the predictors disagreed. On 5424065 all lists missed truth. Keep disagreement and deletion vetoes.

## Reproduction and pool evidence

Use the private [540 setup](consensus540-results.md) with the 539 prerequisites, prepared probes including delivered538, channel538 and clock537, and the pinned synthetic source cfe6fb9130ac96556e3358390fef26f396f9be6f. From a separate private working directory with PYTHONPATH set to the absolute tests/wid0_integrity directory, reuse completed records. Never commit traces, private exports, generated source trees or executables.

```bash
umask 077
export OPENBLAS_NUM_THREADS=1
for step in guarded pilot attribution pending adjacent stop holdout audit cutoff rival timing banks
do
    python3 "$PYTHONPATH/${step}541.py" > "${step}541.private" || exit 1
done
for step in shortlist paired missing channel bracket phase order rivals rotation anchor conflict union
do
    python3 "$PYTHONPATH/${step}542.py" > "${step}542.private" || exit 1
done
```

AMD EPYC 9V74, g++ 14.2.0 C++17 -O2 -static -ffp-contract=off -pthread -DM110D_WALSH_FING_THR=2.0, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0. Synthetic WID 0 SHORT, order 1, 9600 samples/s, SNR referenced to 3000 Hz. Equal dual paths with 0.5 Hz Doppler. Alternate +75 Hz/+20 ppm and −75 Hz/−20 ppm. Payload IDs 5410501–08, 5411501–06 and 5420501–08 use noise ID plus 100 relative to payload except nulls 5410258, 5411194 and 5420258. Single channels 5410063, 5411015 and 5420009. Anchor distances use path envelopes only. Pilot pairs use −3 dB at 1 and 2 ms with 450–2550 Hz, then 1 ms with 300–2350 Hz. The stop check uses −3 dB at 2 ms with 450–2550 Hz. The last screen uses 2 and 1 ms at −3 dB then 2 ms at −5 dB, all 450–2550 Hz. Fixed-pair noise starts at 5412001, 5412021, 5412041 and 5412061 in timing541 case order. All block indices start at zero.

On December 25 I rechecked [PR 37](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/37#issuecomment-8020588955), [issue 39](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/39#issuecomment-8020589229) and [34](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/34). Re-summing 240 reported cells under the frozen design confirmed 10,368 ARM and 10,352 x86 primaries, 108 gains, one new wrong exact loss and zero noise accepts in 192 controls. The controller reports 709/709 per target and 59/144 differing decodes. The private per-task exports are unavailable here. Independent receipt, digest, payload and bridge checks with pool_gate.py and payload_audit.py remain pending. Keep L rejected.

## Residual carrier rotation

[Frequency profile](rotation542.py) isolated a mismatch in the two-path gain model. The receiver estimated 73.2119 Hz on 5420505 at nominal +75 Hz. On a ±3 Hz grid spaced by 0.125 Hz, a shared +1.75 Hz rotation reduced the quadratic clean labelled residual from 24.814% to 0.744%. The noisy common component selected +2.625 Hz and recovered the right word. That same procedure on 5411501 chose +1.625 Hz and sacrificed a correct center winner for a 19-error word. Residual rotation explains much of the fit failure. The frequency profile can also absorb fading, so the minimizer alone does not identify oscillator error.

[Two agreeing neighbors](anchor542.py) at f891048815b20208da9866b7cdce89358b257918 estimated the shared rotation outside each target block, using the receiver timing history and separate complex quadratic gain fits per neighbor. On the original 5420505 B1 it chose +2 Hz and corrected the 19-error projected word. On eight new matched innovations on each of five fixed locks it gained two exact center winners at 5425007 and 5425008, but lost one correct word at 5425041 on 5411503 B5, introducing three errors. Totals were 38/40 versus 39/40. Reject replacement under the zero-loss criterion. Only target additive noise varies. Neighbor observations and the original acquisition are fixed. This measures proposal quality only.

[Retrospective comparison](conflict542.py) kept all six original lists and added the corrected passband center. On 5425008 only that center admitted truth and every predictor was stable. On 5425007 native projections already contained truth. On 5425041 the old lists preserved truth and the native radius-three deletion test vetoed the change. On original 5420505 the corrected center alone admitted truth. Correcting the rotation for scoring also made both aligned predictors choose truth, but neither survived deletion. Correct admission and reliable ranking are separate problems.

[Paired union](union542.py) frozen at 0c97364d5f6c1efd64245e0469e5a1dcb7a19ac2 added a corrected center to each family, kept the four original predictors and required both families to support any accepted word. It paired 5426001–04 on 5420505 and 5426021–24 on 5411503 with the same noise alone. These are conditional block tests. Acquisition, native pass generation and message release are outside this check.

Both arms accepted six correct words and abstained on 5426002 and 5426024. Neither accepted a noise control. Zero incremental gains. Close the fixed screen. Retain the original guard.

## Handoff

The next question is why the clean rotation advantage on 5420505 B1 disappears under single-interval deletion. At fixed lists and receiver timing, log the strongest deletion rival and interval for the two rotated radii on original B1 and abstentions 5426002 and 5426024. Compare to protected 5425041 and beneficial 5425008. Use the exact channel only to measure the rival's distance, then split the held-out error into prediction error on clean samples, noise cross term and gain-training contamination by freezing each gain estimate before swapping the test observations. Check that terms sum to the saved margin. If the dominant error comes from the training set, test a receiver-only gain estimate with that interval and its guard excluded from all fits, including adjacent scored intervals. Retain both-family coverage and abstention on unstable scores. Only freeze a small disjoint check if the original and control words are preserved. No reopening the completed panels. Large trials belong on Sindri.
