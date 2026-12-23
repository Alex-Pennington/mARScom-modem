# WID 0 SHORT · Timing sensitivity and agreement across four scores

December 23, 2026. Local synthetic mechanism study following [the radius comparison](cross510-results.md). Keep stock factor 2, the normal checksum and the weak-block stop. The correct word is used for evaluation only. No raw cache is in Git.

## Does a one-sample shift explain the last rival?

[grid510.py](grid510.py) holds the stock lock, clock, carrier estimate and original union of first and refined lists fixed. Evaluate on the three existing grids with the radius-12 constant gain fit. Their centers differ by one 9600 Hz sample (one quarter chip). Normalize each held-out residual by that grid's received energy. The reference is scored separately. Each entry gives the count of incorrect candidates beating the reference and the best incorrect score minus its score. Positive favors corruption.

| Payload / SNR / block | Words | Early | Center | Late | Mean of three |
|---|---:|---:|---:|---:|---:|
|5101136 / −1 / 0|3,070|1 / +0.000515|0 / −0.003655|0 / −0.003116|0 / −0.003000|
|5101136 / −1 / 6|3,047|7 / +0.002916|1 / +0.000486|0 / −0.000580|1 / +0.000581|
|5101136 / +8 / 0|2,341|0 / −0.035532|0 / −0.044259|0 / −0.037856|0 / −0.039216|
|5101136 / +8 / 6|2,294|0 / −0.013187|0 / −0.019460|0 / −0.018279|0 / −0.017329|
|5101117 / −1 / 6|2,977|0 / −0.011489|0 / −0.012305|0 / −0.006427|0 / −0.011216|

On 5101136 / 5100111 / 5102002 at −1 dB, the same 13-error block 6 rival won early, centrally and on the mean. Late timing dropped that word below the reference by 0.001657. A different word with 20 errors won the actual list because the correct word was absent. The maximum observed list score was 0.056770 early, 0.064991 centrally and 0.056471 late, so maximizing over timing retained the error. The three correct control blocks remained exact. Control 5101117 used fade 5100033 and noise 5102001. Neither the shift nor averaging recovered the missing word.

## Noise in the fit versus the held-out samples

At central timing, replace observations with the identically faded and filtered waveform before additive noise. Retain the original energy denominator. On block 6, the original rival's gap fell from +0.000486 to −0.001368 with clean training, −0.005681 with clean evaluation and −0.005547 with both clean. No listed word beat the reference under any of these three interventions. For block 0 none did even with the original noisy observations.

[roles510.py](roles510.py) repeats that comparison one Walsh interval at a time, recomputing the full ranking. The rival differed in 12 coded dibits. Those bins contributed +0.000877, offset by −0.000391 elsewhere. Largest signed contributions came from bins 2 (−0.001310), 0 (+0.001092), 22 (+0.000844), 6 (−0.000705) and 24 (+0.000693). Replacing only training noise in bin 0 or 7 let the reference beat the list. Replacing only evaluation noise worked in bins 0, 5, 7, 22 or 24. Replacing both worked in 0, 7, 11, 22 or 24. These are overlapping sensitivity tests on one selected trace. Clean observations cannot be supplied to an operational decoder.

## Fixed shift fails on fresh observations

[shift510.py](shift510.py) used four fresh noises on the original fade and four disjoint synthetic fades selected by closeness to the target block 6 magnitude profile alone, each at −1 and +8 dB. Five of twelve cases missed EOM and provided no block 6 grid. Seven had a 360-bit EOM. This comparison examines block 6 only.

- On noise 5106204 the reference was absent. From early to central to late, 21, 71 and 279 words beat the reference.
- On 5107032 / 5106103 / 5108001 at +8 dB, stock block 6 had 15 errors. Both early and central winners were correct. Late sampling ranked four words above the reference and the winner had 19 errors. The mean retained truth. Reject a fixed late shift.
- On the other five available grids, all timing choices selected the correct block 6. Two of those messages were still wrong elsewhere. A correct block alone does not establish payload integrity.

## Can timing agreement protect a broader recovery attempt?

[agree510.py](agree510.py) tests full 40-bit payload blocks before a valid stock EOM, with a byte-length check. Require nonweak quality, alternate boundary win, first/refined disagreement and measured delay zero. Remove the 0.32 quality ceiling in shadow. Require the same unique winner from the original union for central and mean scores at both radii 4 and 12. Only then replay the rotated bits. Stock output bytes and block quality must match before replay. Prefix sums reproduce each original radius-four score to 1e−10. The scores share observations and are correlated.

| Group | Pairs | Stock exact / wrong / missing | Replay exact / wrong / missing | Eligible full blocks | Edits | CPU stock / shadow (s) |
|---|---:|---|---|---:|---:|---|
|Selected failures including two historical regressions|6|0 / 6 / 0|2 / 4 / 0|10|3|8.94 / 22.28|
|Disjoint paired fades and controls|12|6 / 0 / 6|6 / 0 / 6|3|0|17.67 / 21.52|
|Fresh noise on 5106103|4|0 / 3 / 1|2 / 1 / 1|6|2|See combined timing below|
|Fresh payloads on 5106103|4|0 / 2 / 2|0 / 2 / 2|4|0|See combined timing below|

The last eight pairs used 11.80 / 26.07 thread CPU seconds combined. All times are instrumented, stock first, including searches on undelivered inputs. No implementation cost qualification. No exact losses or newly wrong deliveries in these groups. The disjoint panel had no wrong baseline delivery, so it cannot validate repair efficacy. Both nulls stayed missing. The four independent single-path fades were selected from 128 using only simulated magnitude similarity to 5106103. All four −1 dB messages missed and all four +8 dB messages were exact. Both −3 dB dual controls were exact.

**Selected observations.** On 5107032 at +8 dB, block 6 quality 0.3826167 exceeded the usual ceiling. All four scores repaired 15 errors. On 5107106 at −1 dB, block 5 quality 0.2526964 was already below the ceiling. The zero-delay replay repaired 15 errors. On 5107189 at +8 dB all four scores chose the same incorrect word, reducing 23 errors to 15. None of 3,072 listed words was closer than seven bits. The two historical deteriorations remained unchanged. On 5101136 with noise 5106204 the replay retained 68 errors. On the additional draws 5113001 and 5113004 the replay repaired 28 and 14 errors in blocks 4 and 5 respectively. Both were below 0.32. Only the original selected 5107032 repair demonstrates a benefit from removing the ceiling.

## Where agreement failed

[auditshift510.py](auditshift510.py) and [bypass510.py](bypass510.py) trace selected blocks independently of the ordinary eligibility decision. On 5112113 block 4 the radius-four mean alone preferred a 14-error word by 0.0002015, vetoing an otherwise exact repair. On 5112060 only that same mean was correct. Dropping it would leave conflicting 22- and 24-error winners.

On 5107032 / 5106103 / 5113003 at +8 dB, stock had 34 errors at EOM 360. Truth was in each of the three lists below.

| Block | Quality | Alternate won | First/refined bit differences | Incoming errors | Winner errors, center and mean at 4 then 12 |
|---|---:|---|---:|---:|---|
|4|0.261486|Yes|22|10|14, 14, 9, 20|
|5|0.279944|No|20|12|0, 0, 0, 0|
|6|0.370474|Yes|0|12|0, 0, 0, 0|

The boundary decision bypassed block 5. First and refined passes agreed on the wrong block 6. Checking both downstream blocks regardless of eligibility would remove 24 errors while leaving ten, still a wrong delivery. The correct block 4 word won only on the late radius-four grid among the six individual fits. All eight initially exact blocks in the 18-block cache remained correct under four-score agreement. This retrospective block comparison overlaps the paired groups and is not an additional endpoint panel.

**Decision.** Keep the production rules unchanged. Reject the fixed shift. Hold four-score agreement in research. The selected and conditional repairs warrant investigating adjacent blocks, but unanimity can still preserve corruption and the independent panel produced no gains.

**Next test.** Freeze the 5113003 stock endpoint. Compare the current shadow gate with a bounded check of the next two nonweak zero-delay full payload blocks after an eligible disagreement with conflicting votes. Keep the anchor word unchanged and require all four scores to agree for each downstream edit. Log skipped blocks, actual edits and extra CPU. Test the two historical regressions and the 5107189 unanimous incorrect winner. Before any wider experiment use a small disjoint control set selected by fade geometry alone, plus matched noise-only controls. Reject any new wrong, exact loss, null acceptance or increased payload error. If there is no fresh exact gain, keep the rule out of production and examine block 4 timing using independent phase evidence. Give verified private Sindri exports priority.

## Reproduction

Base 4be296313fc808bac399cd3e9295346e639eba84, scripts through 2773f2231e94d3485d2ff4cf6a5d38f6246f807b on sindri/dsp-research. Linux x86_64, GCC 14.2.0 C++17 -O2, Python 3.12.16 assertions on, NumPy 2.3.5. Same SHORT WID 0 three-frame synthetic setup, 9600 Hz, −75 Hz, −20 ppm, 0.5 Hz Gaussian Doppler, 300–2700 Hz audio bandpass, SNR referenced to 3000 Hz before filtering. Dual secondary +0.5 ms at −6 dB. Single-path fading unless specified. No private fleet evidence available. No new requests.

Use a new private scratch directory. Run the build-only Python command and PYTHONPATH setup in [the preceding report](cross510-results.md), skipping its panel loop. Then run the following once. The cache refuses to overwrite prior captures. Keep it outside Git.

```sh
set -e
python3 -c 'import cross510; cross510.build()'
python3 "$PYTHONPATH/grid510.py"
python3 "$PYTHONPATH/roles510.py"
python3 "$PYTHONPATH/shift510.py"
python3 "$PYTHONPATH/agree510.py"
python3 -c 'from agree510 import panel,fresh; panel(fresh())'
python3 -c "from agree510 import panel,fixture; s=[i for i in range(5112001,5113001) if len(fixture(i))==90][:4]; panel([(5107032,5106103,n,'single',8) for n in range(5113001,5113005)]+[(i,5106103,5108001,'single',8) for i in s])"
python3 "$PYTHONPATH/auditshift510.py"
python3 -c 'from bypass510 import extra; extra()'
python3 "$PYTHONPATH/bypass510.py"
```

Grid summaries list count ahead, listed winner errors, strongest incorrect errors and score gap. Replay details give zero-based index, quality, change flag and bit errors of incoming, central and mean at radius 4, then central and mean at radius 12. CPU fields use nanoseconds.
