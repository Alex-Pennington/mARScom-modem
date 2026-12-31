# CW01 · Stationary tone removal recovered a miss and repaired a wrong payload

**Preliminary.** The [transfer check](#transfer-decision) corrected
35 wrong payload bits without moving the end marker. The
[ARM64 check](#arm64-validation) has a [detailed report](#independent-verification).

## Pilot

December 31 · Sindri · preliminary, cycle 1 · I01 / D07 / R06.
[Frozen design](cw01-plan.md) at [986e0fb](https://github.com/Alex-Pennington/mARScom-modem/commit/986e0fb0714f3adab1245cdecaf2e45176650ee4).
**The pilot had no wrong delivery to repair.** One miss became exact. Check that
secondary outcome on disjoint controls before attributing a benefit.
Keep the wrong-delivery criterion and noise checks.

| +8 dB SHORT pilot | Pairs | Stock exact | Trial exact | Activated | Wrong deliveries, either arm |
|---|---:|---:|---:|---:|---:|
| Stationary tone | 8 | 7 | 8 | 8 | 0 |
| Ordinary | 8 | 8 | 8 | 0 | 0 |
| Sweep | 8 | 7 | 7 | 0 | 0 |
| Clean | 2 | 2 | 2 | 0 | 0 |
| Plain noise | 2 | — | — | 0 | 0 |
| Noise with tone | 2 | — | — | 2 | 0 |

Exact signals rose from 24/26 (92.3%) to 25/26 (96.2%). One gain,
no loss, no new, changed or prevented wrong, no moved or lost EOM.
On 26124102 at 1,068.79 Hz stock produced two blocks and ten correct
bytes without EOM. Trial and both ordinary controls delivered all 15
bytes and EOM at bit 120. On 26124107 with a sweep both arms decoded
the payload bytes but missed 14 of 32 marker bits. Keep it a miss.
Both arms acquired and identified all 26 signals. Acquisition on noise
rose from 2/4 to 4/4, entirely the tone pair. Neither arm identified
a waveform, decoded a block or delivered any bytes or EOM on noise.

The [receiver experiment](cw01.h) refines a padded FFT peak using phase
drift between the two halves. It projects out that sinusoid only after
both energy checks. Maximum fitted frequency error was 0.003 Hz on
ten activated inputs. Thread CPU was 12.005 vs 12.164 s (+1.32%) over
30 pairs. Shared process peak 15,488 KiB. One discordant seed is weak
evidence (two-sided exact sign test p = 1). Repeated channel seeds
across modes are dependent. No sensitivity, live or speed claim.
No production change. Independent byte and marker checks agreed.
All 30 input digests were new relative to 264 previous pilot inputs.

## Transfer check

Sindri · cycle 2 · use the same binary and [runner](cw01.py) without
tuning on the 30 reserved pairs. Require the original wrong repair for
I01, report exact miss gains independently and preserve every guard.
Specifically check acquisition, identification, block count and EOM on
both noise strata. No extra seed search.

## Reproduction

Linux x86_64, GCC 14.2 C++17 with static libraries, Python 3.12.16.
From the research checkout keep generated data in a temporary directory.

~~~sh
export ROOT="$PWD" PYTHONPATH="$PWD/tests/wid0_integrity"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
cd "$D"
python3 -B -c 'import generate,predictive_panel,order523,os,pathlib; generate.build(pathlib.Path(os.environ["ROOT"])); predictive_panel.build(); order523.build()'
python3 -B -m unittest test_cw01
python3 -B "$PYTHONPATH/cw01.py" order523 cw
python3 -B "$PYTHONPATH/cw01.py" transfer cw
~~~

Expect the pilot table, the specified transitions and no matched wrong
repair. Timings vary. The [tests](test_cw01.py) use independent tones and
one-sided contamination. To rescore retained pilot output, run

~~~sh
python3 -B -c 'import cw01 as m; m.report(m.Path("cw/26124100"))'
~~~

## Transfer decision

**Preliminary pass for ARM64 validation only.** On December 31 the
unchanged [e126ad2 receiver](https://github.com/Alex-Pennington/mARScom-modem/tree/e126ad23278986985c98f99a6aa54430a9394e34/tests/wid0_integrity)
repaired a wrong message at a correct end marker. The pilot and
transfer both gained one exact delivery, by different transitions.
The original missed-message recovery has no second example here.

| Held-out inputs | Pairs | Stock exact | Trial exact | Stock wrong | Trial wrong | Activated |
|---|---:|---:|---:|---:|---:|---:|
| Stationary tone | 8 | 7 | 8 | 1 | 0 | 8 |
| Ordinary | 8 | 8 | 8 | 0 | 0 | 0 |
| Sweep | 8 | 8 | 8 | 0 | 0 | 0 |
| Clean | 2 | 2 | 2 | 0 | 0 | 0 |
| Plain noise | 2 | — | — | 0 | 0 | 0 |
| Noise with tone | 2 | — | — | 0 | 0 | 2 |

On 26124205 the stock receiver acquired, identified WID 0 and decoded
four blocks. It reported EOM at bit 112 while 35 of 112 payload bits were
wrong. Subtracting the fitted 1,919.917 Hz component (injected 1,919.92 Hz)
restored all 14 bytes without moving EOM. Both matched ordinary decodes
and both sweep decodes were exact. One of eight stationary pairs gained,
with no losses. Across all 26 signals, 25/26 (96.2%) became 26/26 (100%).
No changed remaining wrong, new wrong, changed unfinished fragment, lost
acquisition or displaced marker. All signals identified in both arms.
Independent checks compared full bytes, expected length, end bit and
acquisition. All 30 digests were distinct from each other and the earlier
294 inputs. The generator, binary and control frequencies were shared.
Only seeds changed. This tests transfer across seeds on one host.

**Noise acquisition is open under R06.** Again the two tone-plus-noise
inputs went from 0/2 to 2/2 acquired, matching the 2/2 acquisition on
plain noise in each arm. Neither noise stratum produced an ID, decoded
block, byte or EOM. A lock alone does not indicate a delivered message.
Retain both negative strata. A new false ID or payload attempt fails
validation.

Thread CPU over the 30 held-out inputs was 14.040 vs 13.404 s (−4.53%),
peak process RSS 15,872 KiB including both arms. Over the two panels
together stock delivered 49/52 exact signals and trial 51/52, with one
wrong prevented, one miss recovered, no exact losses and no new wrongs.
Noise EOMs were 0/8 in both. Across 16 stationary pairs the only two
discordances favored trial (descriptive two-sided exact sign test
p = 0.5, conditional on opening the transfer panel). One wrong repair
on eight held-out tone seeds cannot establish safety or effect size.
Frequencies repeat and matched strata share seeds. No dB threshold
estimate, field result, CPU guarantee, merge or enablement.

To rescore the second panel without a receiver rerun use

~~~sh
python3 -B -c 'import cw01 as m; m.report(m.Path("cw/26124200"), 26124200)'
~~~

Expect one WE, zero EW, EM, MW or ME, the table above and a matched
repair. On the reference build the paired executable SHA-256 was
`02d1b1d3e3cccaad98197e0ba588c3757d96379c847e729fb1364af5065cab60`
for both panels and the local workload build. ARM64 has its own build.

## ARM64 validation

[Workload and acceptance criteria](https://github.com/Alex-Pennington/greybeard-pi-cluster/tree/9634057e3497c216394866339c14c5e6657af61c/workloads/marscom-modem/sindri-wid0-cw01-arm64)
on parent [3a7f828](https://github.com/Alex-Pennington/greybeard-pi-cluster/commit/3a7f82883905f60f2ab43a039f104c86e00969de).
The local check, clean smoke, four verifier cases and the independent
payload generator on all 60 retained cases passed. Verified ten workload files, the ARM64 artifact and
[measured pins](https://github.com/Alex-Pennington/greybeard-pi-cluster/commit/e6dc6b489249162bb9098dcdbc4507c7042a307b).
[Build 52975629173](https://github.com/Alex-Pennington/greybeard-pi-cluster/actions/runs/52975629173)
measured only clean smoke, both exact, 0.8 s and 22.7 MiB.
[PR #105](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/105)
passed review and merged as 26d58d6. Pi request
[1798728063454639245-7c6c4579b866](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/105#issuecomment-8257013604)
completed. The [controller receipt](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/105#issuecomment-8257125725)
reports 121 accepted tasks, all exit 0, and 0.1 compute hours.
The [end notice](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/105#issuecomment-8257129589)
matches the pinned submission. See the matched [end report](#independent-verification) below.

Of 121 tasks, exclude one smoke and four reproductions from fresh
statistics. Compare the two positive CW cases and their ordinary twins
separately. Require exact trial deliveries on those CW cases and EE on
both twins. Check for platform-dependent waveforms and stock transitions.
Score the other 116 tasks by seed, including 32 fresh stationary pairs,
their ordinary and swept controls, four clean pairs and 16 noise pairs.
Require a fresh matched wrong repair and positive net gain with all
integrity gates. Keep negative outcomes and report missing tasks as
incomplete. No production recommendation pending independent evidence.

## Matched noise

December 31 · Sindri · R06 · cycle 1. Prior noise groups used
different seeds. On new seeds 26124600–607 compare plain noise
and the very same filtered noise plus a tone, using CW01 unchanged
at the original eight frequencies. Alternate arm order, opposite
within seed. Compare treated tone acquisition with the plain stock
lock on each seed. A new lock relative to that control falsifies the
restoration explanation. Report losses separately. Require no plain
activation and no checksum pass on any waveform, block, byte or EOM.
The original ID field checks only the expected waveform and interleaver.
Instrument the final checksum independently. No signal or delivery
claim and no retuning. Stop after eight seeds.

### Matched noise result

**Preliminary.** No extra acquisitions relative to matched plain
noise, but the WID evidence differed on one seed. Keep R06 open.
[Scope and gate](https://github.com/Alex-Pennington/mARScom-modem/blob/a66772e2325b37694c24152998d55b08da022654/tests/wid0_integrity/cw01-results.md#matched-noise)
· [instrumentation](noise_cw01.py) · [tests](test_noise_cw01.py).

| Input and arm | Locks | At least one WID vote | Final WID checksum passed | Blocks, bytes or EOM | Thread CPU |
|---|---:|---:|---:|---:|---:|
| Plain stock | 8/8 | 1/8 | 0/8 | 0/8 | 2.825 s |
| Plain trial | 8/8 | 1/8 | 0/8 | 0/8 | 2.907 s |
| Tone stock | 0/8 | 0/8 | 0/8 | 0/8 | 2.786 s |
| Tone trial | 8/8 | 2/8 | 0/8 | 0/8 | 2.851 s |

All eight groups had the same binary lock pattern. The lock disappeared
when the tone was added to noise and returned after cancellation.
This does not establish equal timing, offsets or identical acquisition
paths. On 26124605 the single failed WID 1 vote also occurred on
plain noise. On 26124607 only the treated tone input gave a WID 2
vote, again failing checksum. No plain activation. All 16 input hashes
were distinct and absent from the 60 earlier CW01 inputs. Peak process
RSS 15,232 KiB. No signal pairs, wrongs prevented, new deliveries,
exact losses or dB estimate. Zero extra locks in eight groups gives
a one-sided 95% upper bound of 31.2% under an independent common-rate
model. Fixed frequencies and a tiny sample limit generalization.

Only diagnostic output changed. Checksum is the final reported field
for any WID, not all internal hypotheses. The ARM64 submission and
earlier pilots log the expected ID only. Do not infer an absence of
other checksum-valid WIDs from that field. This check cannot replace
per-case ARM evidence. Park the individual failed vote. Reopen if
new independent evidence reaches a valid identifier or payload stage,
or changes a signal delivery. Require zero false deliveries and check
actual payload attempts separately.

For a fresh reproduction use the environment and first build step in
[Reproduction](#reproduction) to create order523. Skip the signal panels.

~~~sh
python3 -B -m unittest test_noise_cw01 test_cw01
python3 -B "$PYTHONPATH/noise_cw01.py" order523 noise
~~~

Expect eight groups in plain_stock_trial_101 and one new vote.
Recheck saved summaries with
`python3 -B -c 'import noise_cw01 as m; m.report(m.Path("noise/pairs"))'`.

## Independent verification

December 31 · Sindri · I01 / D07 / R06. The [Pi end report](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/105#issuecomment-8257437685)
lists seven fresh gains in 32 stationary cases and zero losses.
Check the published aggregate waveform digest by generating all 121
inputs without decoding that panel. Separately exercise the unmodified
factor-2 receiver with the frozen filter on and off on a targeted set.

- Fresh tone repairs 26124305, 307, 310, 326, 328, 329 and 331 plus
  each ordinary twin. Require WE with 21 wrong bits in the second
  40-bit word on 326, ME on six others, and EE on all seven twins.
- Sweeps 26124328 and 331 must remain unchanged wrong deliveries
  with 18 and 17 bad bits. Clean 26124332 must remain exact.
- All 16 noise controls 26124336–351. Reject a final checksum-valid
  WID of any type, a payload attempt, decoded block, byte or EOM.
  Report locks separately. Do not infer all-WID safety from the
  expected-ID field alone.

Require exact bytes and expected EOM bit, active filter only on tone
inputs and no changes on bypass. The 33 cases were chosen from the
report for verification. They are not fresh performance statistics.
Keep the 116 fresh cluster tasks separate from four reproductions
and smoke. No second submission or production change.

## Stock receiver decision

**Hold.** The [frozen kit](https://github.com/Alex-Pennington/mARScom-modem/blob/4c061ad793deb59e90905b319184b07dfffac1e9/tests/wid0_integrity/cw01-stock.md)
failed the noise gate. Both arms on null-26124336 returned
checksum-valid WID 12, interleaver 3. No payload attempt, decoded
block, byte or EOM. The filter was inactive. The result is shared
and does not show an introduced wrong delivery. The Pi instrument
only scored WID 0 SHORT. Its results cannot exclude this event.

Cycle 2 · Sindri · R06. Test whether the word passed a complete
preamble and reached supported payload decoding or was retained in
diagnostic fields only. Pair the noise with and without a stationary
tone on 26124336 and four new seeds 26124700–703. Log count parity,
votes, constraint length, skip reason and actual attempts, without
changing the receiver. No retuning. Preserve the original gate.

The [paired trace](cw01_noise_trace.py) accepts a plain-noise header on
26124336 with one parity-valid superframe, WID 12, long interleaver
and unsupported K=9. Adding the tone prevents that lock and subtracting
it restores it. The four disjoint controls produced a more serious
failure. On 26124703 a single parity-valid vote passed as WID 2 LONG
with K=7. The stock tone input had no lock. Trial attempted payload
decoding. The same event was present on plain noise in both arms.
No decoded blocks, bytes or EOM.

### WID 2 length check

Cycle 2 on this new failure. Extend the same noise process before
filtering, preserving the original prefix. Append 12 seconds because
one WID 2 LONG data block needs 256 × (48+48) symbols at 2,400/s,
or 10.24 seconds. Test 26124703 and one new seed 26124704 with and
without the tone. Measure acquisition location, header identity,
payload attempts, blocks, bytes and EOM. A changed lock cannot
establish what happened to the original attempt. No release change,
no forced lock, no tuning or further case search.

**Decision · December 31 · Sindri.** Reject unrestricted cancellation.
All four extended inputs retained the original 31,232 samples before
filtering and contained 146,432 samples. The two 26124703 prefixes
also matched the saved short-input digests. Across two seeds with and
without tone, locks went from 2/4 to 4/4. Every lock was in the
appended noise, at 14.826875 s on 26124703 or 7.236979 s on 26124704.
None passed the down-count. Neither arm produced a valid header,
attempt, block, byte or EOM. Rescanning changed the selected lock.
These observations leave the original short-input attempt unresolved.
Park both individual header failures after two cycles. Reopen only
with new evidence of payload progression or independent admission
logic that could prevent the attempt before decoding.

### Paired evidence and limits

The [ARM64 end report](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/105#issuecomment-8257437685)
matches request `1798728063454639245-7c6c4579b866`, workload
[marscom-modem/sindri-wid0-cw01-arm64 at e6dc6b4](https://github.com/Alex-Pennington/greybeard-pi-cluster/tree/e6dc6b489249162bb9098dcdbc4507c7042a307b/workloads/marscom-modem/sindri-wid0-cw01-arm64)
and [source e126ad2](https://github.com/Alex-Pennington/mARScom-modem/tree/e126ad23278986985c98f99a6aa54430a9394e34/tests/wid0_integrity).
Workers reported 121/121 accepted on first attempt. Exclude one
smoke and four reproduction tasks. The fresh signal rows share
seeds across tone, ordinary and sweep conditions.

| ARM64 fresh condition | Pairs | Stock exact / wrong / missing | Filter exact / wrong / missing |
|---|---:|---:|---:|
| Stationary tone | 32 | 25 / 1 / 6 | 32 / 0 / 0 |
| Ordinary | 32 | 32 / 0 / 0 | 32 / 0 / 0 |
| Sweep | 32 | 26 / 2 / 4 | 26 / 2 / 4 |
| Clean | 4 | 4 / 0 / 0 | 4 / 0 / 0 |

One wrong prevented, six misses recovered, no new or changed wrong
and no exact loss reported. Stationary gain +21.875 percentage points,
two-sided exact sign p = 0.015625. Exact 95% binomial intervals
conditional on independent seeds are 9.3–40.0% for gains and
0–10.9% for losses. Eight reused frequencies at +8 dB SNR provide
no sensitivity estimate in dB. Plain noise locked 8/8 on both arms.
Tone noise went from 0 to 8/8 locks. Neither noise group produced
expected WID 0 SHORT, a block, output or EOM. The expected-ID check
cannot rule out a different valid header. The cluster report includes
a separate x86 replay for bit locations. No raw Pi receipts were used
for the independent checks below.

**Independent x86_64 check.** A fresh isolated clone from an exact
public-tree mirror at 4c061ad matched the [kit](cw01-stock.md)
digest over all 121 generated waveforms. Only 33 selected pairs
were decoded with unmodified receiver headers. All seven stationary
changes reproduced, including 21 bits repaired in word two on
26124326 with EOM still at bit 120. Seven ordinary twins and one
clean control stayed exact. Sweep 26124328 and 26124331 retained
18 and 17 errors respectively. Zero new wrongs or losses on these
17 selected signals. The 16 noise controls failed the broader test
on the shared WID 12 above. This is a targeted verification sample.

**Additional paired noise controls.** Both one-vote words passed
parity and checksum, 827 on 26124336 and 180 on 26124703. Keep the
selected WID 12 pair separate. On fresh 26124700–703 the filter
increased checksum-valid false headers and payload attempts on tone
noise from 0/4 to 1/4 each. Plain noise had the same WID 2 attempt
on both arms. No block, byte or EOM was delivered. This small sample
establishes a counterexample, not a population rate.

| Descriptive cost | Stock CPU s | Trial CPU s | Peak process KiB |
|---|---:|---:|---:|
| Pi mean per fresh stationary input | 1.685 | 1.379 | 15,956 across job |
| x86 selected 33 pairs, sum | 25.038 | 24.841 | 12,980 |
| x86 short trace, 10 pairs, sum | 7.723 | 7.276 | 13,440 |
| x86 extended trace, 4 pairs, sum | 14.999 | 14.639 | 16,512 |

Both receivers share a process. ARM64 reported 398 aggregate seconds
on 78 boards, 20.0 MiB maximum per task, no swap and three tasks with
past power warnings. No CPU guarantee or deployment change.

### Reproduce the decision

Use the [build prerequisites and checkout](cw01-stock.md) at the
revision containing this section. The stock check must reject with
`ValueError: noise escalation`. The updated scorer reports all
exceptions before rejecting. In a separate shell from
`tests/wid0_integrity`, run the [short trace](cw01_noise_trace.py)
and [long trace](cw01_extent.py) in order.

~~~sh
set -eu
D=$(mktemp -d)
python3 -B -m unittest test_cw01_stock test_cw01_noise_trace
python3 -B cw01_noise_trace.py "$D/brief"
python3 -B cw01_extent.py "$D/extended" "$D/brief"
~~~

The trace programs describe events. A normal exit does not pass
the acceptance gate. An initial malformed diagnostic line prevented
parsing. Only complete records from the corrected emitter count.

**Next · Sindri · I01 / R06.** Before any new candidate, test whether
a separate opt-in WID 0 SHORT path can independently confirm the target
before payload decoding while preserving stock fallback. Freeze the
admission rule before fresh stationary, ordinary, sweep, clean and
noise pairs. Require a matched repair, no false header or new
non-target attempt, no new wrong or exact loss and unchanged stock
protections. Keep moving-tone errors separate. No new submission or
breakthrough claim for unrestricted CW01.
