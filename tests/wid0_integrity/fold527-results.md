# WID 0 SHORT · why two fresh wrong deliveries need different repairs

December 24, 2026. Keep factor 2. The [previous experiment](clean526-results.md) left three third-ranked state leaders. The new interleaved test rejected both correct words along with the damaging one. Following that failure, fresh noise exposed two distinct problems on the same single-path fade. The correct word survived in both lists on 5270201 and disappeared from both on 5270203.

## Guarded ranking on the original block 1 grids

[fold527.py](fold527.py) regenerates both receiver lists, checks their union and verifies the six-bit start state of every path. Within each state each pass retains 24 words. The best refined state leader is the highest-scoring word among the 64 rank-one refined paths. For each of the 40 Walsh intervals use its index modulo four as fold. Hold out each fold and an additional 32 half-chip samples on both sides for training exclusions, the 16-chip radius of the combined pulse. Train each candidate's quadratic complex gain on the remaining samples and score the held-out intervals once each. A second solve using QR and monomials reproduced every prediction to 1e−10. The waveform list was selected on the full observations, so this test holds out samples from gain fitting only.

All nine words below came exclusively from the refined pass. Each entry gives decimal start state / rank within that state / number of wrong bits. Positive margins favor the leader over the indicated rival. Values are summed held-out residual differences divided by observation energy and multiplied by 1,000.

| Seed | Leader | Rival 1 | Rival 2 | Margin 1 | Margin 2 |
|---|---|---|---|---:|---:|
| 5260301 | 8 / 1 / 0 | 12 / 2 / 23 | 12 / 5 / 23 | −7.006 | −7.179 |
| 5260101 | 24 / 1 / 0 | 35 / 18 / 22 | 35 / 19 / 24 | +0.599 | −3.172 |
| 4701030 | 19 / 1 / 23 | 10 / 2 / 12 | 18 / 15 / 0 | −3.647 | −1.080 |

Require both margins positive. All three fall back to stock. The test also rejected correct full-list winners 5250108, 5240504 and 5260102. Reject it as a discriminator.

[Alternative response](pulse527.py) trained a nine-tap complex filter from the first known preamble frame at two samples per chip. It used four contiguous validation folds and trimmed both payload edges equally for nominal and fitted comparisons. Total held-out preamble improvement was negative for every direct-path target. On 5260101 the fitted winner had 24 errors versus 22 with trimmed nominal templates. On 5260105 block 6 it introduced 17 errors into a correct word. Reject unconditional transfer.

## Sensitivity to the chosen starting bit

[cuts527.py](cuts527.py) joins forward and backward maximum scores at each boundary, requiring the same original start and end state. It verifies the native leaders and three explicit rotations. Among the top eight quadratic words, choosing the word that leads its state at the most cuts selected a 23-error word on 4701030 at all 40 cuts of its own state comparison. The reference led at zero. This vote also lost the 5250108 and 5240504 repairs.

[rivals527.py](rivals527.py) froze an exploratory exception at b3d8823c6d8956ac03fc3f98f6f6a07f8b57cb77. On a direct-path disagreement, take the best refined leader in the top eight if at least two words precede it, all belong to the refined pass and share one different start state. Preserve stock on unresolved disagreement or endpoint change. Replaying the prior decision independently on exceptions confirmed 23→0 and 19→0 errors on the selected 5260301 and 5260101, with 4701030 staying at 21. [Boundary audit](rotate527.py) recomputed exact width-24 scores for the fixed shortlist. The exception repaired those two words at only 13/40 and 3/40 boundaries. The rotations test sensitivity within the same observation and are not independent trials.

- On fresh payloads 5270101–104 sharing the original 4701030 fade and noise stream, both prior and experimental rules repaired 23, 19, 20 and 26 errors. The exception contributed none.
- With new payload and noise draws 5270201–204 and 5270301–304, two singles missed and the other two delivered 20 and 16 errors. No exception fired.
- Independent 5270401–404 gave two exact singles, one exact dual and one silent null. No recovery calls. Hold the exception out of the next test.

## Trace and mechanism

[Matched trace](trace527.py) verified the waveform hashes and exact stock decoder output. All errors in each 104-bit delivery were in payload bits 40–79. Both reported the correct EOM position. [Admission audit](admit527.py) showed the following.

- **5270201**, audio prefix 275a9ec8190b3383. The correct refined output ranked sixth in its first-pass state, first in its refined state and eleventh by quadratic waveform fit. The first list contained truth at 26/40 boundaries, the second at 40/40. The stock recovery proposal overwrote it with 20 errors. The two-path held-out residual favored retaining the refined word by 0.019337 of received energy. Expanding the list unconditionally pushed truth to rank 175.
- **5270203**, audio prefix 300becfe6eb2d0cf. Truth ranked 848th and 244th within its state. It missed both width-24 lists at all 40 boundaries and lay at least 15 bits from every retained search parent. Inserting it for diagnosis put it first under the direct quadratic fit. The receiver-only alternative smoothed the projected gain from [526](trend526.py), evaluated each Walsh option against the uniform mean of neighboring waveforms, and generated a separate width-24 closed list. Among 1,521 new words it recovered the reference at rank one in its state. The highest soft-score word had 25 errors. Quadratic rescoring picked the correct one.

## Paired replay

[replay527.py](replay527.py) froze at 34631b934acc69c8dbaea466790cc15bac91c99e before the following validation. Use [agree526](agree526.py) as the prior. Only enter on one direct recovery call with disagreement and one stock recovery call. If the refined word occurs in the first list, retain it when its two-path held-out loss beats the stock proposal. Otherwise, for a refined word absent from that list, accept a newly added unique quadratic winner only if it leads its projected state. Recheck the block symbol, refined word and stock proposal inside the receiver. Replay through EOM and fall back to stock on a changed endpoint or call count. The selection object excludes reference labels. CPU and memory of this multiple-replay diagnostic cannot qualify a single-pass receiver.

Both selected deliveries recovered exactly at their original EOMs. The other three checks, 4701030, 5260101 and 5260301, stayed at stock's 21, 19 and 23 errors respectively. The agreement exception from rivals527 was excluded.

| Fresh payload | Noise | Stock → prior → test errors | Interpretation |
|---|---|---|---|
| 5270501 | 5270301 | 21 → 17 → 17 | Prior change |
| 5270502 | 5270303 | 21 → 21 → 21 | Correct full winner already in the original list |
| 5270503 | 5270301 | Missing throughout | No call |
| 5270504 | 5270303 | 12 → 0 → 0 | Prior repair |
| 5270601 | 5270701 | 19 → 19 → 27 | Harmful retention |
| 5270602 | 5270702 | 8 → 8 → 18 | Harmful retention |
| 5270603 | 5270703 | 15 → 19 → 19 | Prior rule also fails |
| 5270604 | 5270704 | 24 → 20 → 20 | Prior partial repair |

All eight used fade 4701030. The first four reused noise streams from the selected cases. The last four used disjoint noise streams. **Reject the retention fallback and the prior agreement rule.** Both retention regressions had first-list membership and positive predictive advantages (+0.015674 and +0.006717). On 5270601 truth ranked tenth in its refined state and won the unrestricted quadratic comparison. On 5270602 it ranked 21st in its state and 103rd by quadratic fit. The added list missed it and pushed its rank to 163. On 5270603 truth missed both lists at ranks 8641 and 104, returned at projected state rank three, and still lost to 46 extended-list candidates. The projected-only exception did not fire on a fresh delivery. Keep it experimental.

Independent 5270801–803 gave an 18-error single, a missing dual and a silent null under all three decisions. No exact loss or new wrong from a previous exact or missing delivery in this validation. The paired damage within wrong deliveries is sufficient to reject the changes. The wide and supported close-path branches and the marker fallback are inherited from [526](clean526-results.md). These are prior controls, not new independent evidence.

## Independent 18-error single

[Entry trace](entry527.py) verified the stock audio hash prefix 7a7e407847301afc and isolated the 18 errors to block 7. Quality 0.334319969 exceeded 0.32. The alternate boundary already won 12.8690 to 10.3373. The detector returned zero lag on this simulated single path. Forcing quality, boundary or both yielded zero recovery calls and the same 18 errors. The first and refined words differed by 19 bits.

[Direct capture](direct527.py) disabled the two-column fit and logged only the templates, candidate sets and observations needed for direct analysis. It verified identical stock outputs across all three capture arms. For block 7 the reference survived exactly at the first pass width limit, rank 24, and at refined rank 3. It led its projected state. The quadratic direct score placed it first over both the original union and the enlarged list. Blocks 6 and 8 stayed correct.

[Zero-lag diagnostic](zero527.py), frozen at a274f71afc68b7f6cab31aa287abbfb56ae98144 before the fresh checks, starts only from a WID-confirmed stock EOM with zero native recovery calls. Consider nonweak blocks with alternate boundary support, disagreeing passes and zero detected delay. Require a unique direct quadratic winner from the original union, membership in both lists and leadership within its projected state. Accept only one proposed change per burst. Replay the identical audio, match the original symbol and refined word before replacement, and keep the edit only on unchanged WID and EOM status and position. This tests an offline multiple-pass rule. The transmitted word is stripped from the selection input.

On 5270801 two blocks qualified and only one produced a proposal. Full replay repaired all 18 errors at EOM 424 and preserved every other block. This is a discovered case. The ordinary projected-list soft winner alone was never used for replacement.

On the original 5270801 fade and length, 5270901–902 reused the noise stream and stayed exact. With new streams 5271003 and 5271004, 5270903 delivered six errors in block 7 and 5270904 stayed exact. Independent 5271101–103 produced a single miss, an exact dual and a silent null. The rule proposed zero edits in these seven checks.

[Support audit](support527.py) found the direct quadratic winner correct in all eight eligible blocks across the selected case and its four payload controls. For 5270903 block 7 the correct word ranked fourth in its first-pass state and second in its refined state. It also ranked second in its projected state, so the projected leadership check discarded it. The strongest projected soft path itself had six errors. The correct word won even after adding every projected candidate to the quadratic search.

[Three-list challenge](intersection527.py) required a unique full-union quadratic winner appearing anywhere in each of the three lists. Selected 5270903 replayed exactly at 424, recovering all six errors. Freeze 36b8b4849e75270da97cc98c66796a3498bc7aa4 preceded the fresh draws below.

- New payloads 5271201 and 5271202 on the 5270801 fade and 5271003 noise stream retained 27 and 19 errors respectively. With new noise streams 5271303 and 5271304, 5271203 and 5271204 were already exact. Independent 5271401–403 gave a single miss, exact dual and silent null. No fresh changes. Both direct-only variants remain unqualified.
- On 5271201 block 7 the correct word ranked 316th and 14th in its two native states. Block 10 ranks were 165 and 2. In both blocks the receiver-only quadratic winner was correct over the original and enlarged lists. First-pass membership prevented both edits. The one-change limit would also block a simultaneous repair. The 24 errors in block 7 and three in the last 24 payload bits precede a correctly located EOM. No end-to-end gain is claimed for those proposed words.
- On 5271202 block 7 the correct direct winner passed all three membership checks at ranks 4, 1 and 1. The alternate boundary lost 11.9960 to 12.8922. Quality was 0.310781784 and measured delay zero. The alternate requirement excluded the block before candidate scoring.

## Selected paired interventions

[joint527.py](joint527.py) at 7918c393e922297d9a085962c734d3da78f376c9 used known failure locations and required the receiver's original and enlarged direct winners to agree. Each unedited trace matched decoded bytes, WID, EOM and block count on the original hashed audio. Each edit rechecked the refined word at the addressed symbol. This establishes what the words would have done at those locations. Selecting the locations with knowledge of the errors precludes an independent performance claim.

| Payload | Blocks changed | Remaining wrong bits | EOM bit |
|---|---|---:|---:|
| 5271201 | None | 27 | 424 |
| 5271201 | 7 | 3 | 424 |
| 5271201 | 10 | 24 | 424 |
| 5271201 | 7 and 10 | 0 | 424 |
| 5271202 | None | 19 | 424 |
| 5271202 | 7 | 0 | 424 |

For 5271201 the two selected words were 11th and first in their respective projected states. After undoing the six-bit rotation, only local bits 6, 7 and 11 changed in block 10. The 16 marker bits there stayed intact. Both payloads shared the 5270801 fade and 5271003 noise stream. **Retain the direct score for further testing. Reject automatic use of any rule evaluated here.** The open question is how to select the edits from receiver evidence alone across other fades.


## Reproduction and pool evidence

Start at 4ecfbc312c7ff9d907109992f8d79780b84b56e0 with [526](clean526-results.md) prepared, pinned cfe6fb9130ac96556e3358390fef26f396f9be6f simulator sources, and the scripts here. Use fresh private scratch, Linux x86_64, GCC 14.2.0, static C++17 -O2 -ffp-contract=off, Python 3.12.16, NumPy 2.3.5 and SciPy 1.17.0. Set PYTHONPATH to the research tests/wid0_integrity directory. Synthetic SHORT at 9600 Hz, −3 dB referenced to 3 kHz, 0.5 Hz two-sigma fading. Channel 4701030 uses −75 Hz, −20 ppm and 450–2550 Hz. Channel 4700985 uses +75 Hz, +20 ppm and 300–2700 Hz. Fresh independent bursts use real-first draws, paired ±75 Hz and ±20 ppm, 450–2550 Hz, dual spacing 1 ms and equal powers where selected. The independent 5270801 uses +75 Hz and +20 ppm. Keep captures and worker data private.

```bash
export OPENBLAS_NUM_THREADS=1
python3 "$PYTHONPATH/fold527.py"
python3 "$PYTHONPATH/pulse527.py"
python3 "$PYTHONPATH/cuts527.py"
python3 "$PYTHONPATH/rivals527.py" challenge
python3 "$PYTHONPATH/rivals527.py" fresh
python3 "$PYTHONPATH/rotate527.py"
python3 "$PYTHONPATH/trace527.py"
python3 "$PYTHONPATH/admit527.py"
python3 "$PYTHONPATH/replay527.py" check
python3 "$PYTHONPATH/replay527.py" fresh
python3 - <<'PY'
from admit527 import inspect
from audit525 import audit, read
for seed in (5270502, 5270601, 5270602):
    audit(read(seed))
    inspect(seed, 1)
PY
python3 "$PYTHONPATH/entry527.py"
python3 "$PYTHONPATH/direct527.py"
python3 "$PYTHONPATH/zero527.py" check
python3 "$PYTHONPATH/zero527.py" fresh
python3 "$PYTHONPATH/support527.py"
python3 "$PYTHONPATH/intersection527.py" check
python3 "$PYTHONPATH/intersection527.py" fresh
python3 - <<'PY'
from support527 import *
audit525.root = work
for f in sorted(work.glob('52712*.*.3')):
    examine(*map(int, f.name.split('.')[:2]))
from direct527 import *
from support527 import examine
t, order, _, _ = list(trials('fresh'))[8]
seed = 5271202
path = probe/str(seed)
os.environ.update(PAYLOAD524=str(seed), NOISE526='5271003', OUT525=str(path), SHIFT524='0', INDEX527='7')
digest, (_, truth, [stock]), _ = run([*t[:-1], '0'], order, path, exe=baseline/'probe')
d, (_, ref, arms), logs = run([*t[:-1], '023'], order, path, True, probe/'probe')
assert digest.startswith('7f79cdf518c8a89a') and d == digest and truth == ref
assert all(a[:5] == stock[:5] and a[-1] == stock[-1] for a in arms)
path.unlink()
print(logs[:2], flush=True)
audit525.root = probe
examine(seed, 7)
PY
python3 "$PYTHONPATH/joint527.py"
python3 - <<'PY'
from joint527 import *
audit525.root = dest
for seed, j in [(5271201, 7), (5271201, 10), (5271202, 7)]:
    z = read(seed, j)
    w = winner(z)
    extra, _ = projected_list(z)
    bits = np.roll(((z.initial ^ w) >> np.arange(40)) & 1, 6)
    print(seed, j, np.flatnonzero(extra == w) % 24 + 1, np.flatnonzero(bits))
PY
```

Rechecked [#37](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/37#issuecomment-8020588955), [#39](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/39#issuecomment-8020589229) and [#34](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/34). Summing the 240 posted rows again reproduced the [prior assessment](order523-results.md) against the [frozen design](https://github.com/Alex-Pennington/mARScom-modem/blob/5aecb54b4ee1d018245d029f54ecff6ba612c144/tests/wid0_integrity/POOL_ENDPOINT.md). The 20,720 primary pairs contain 108 gains and one exact loss to a new wrong delivery. Zero of 192 nulls delivered. Task counts, bridge comparisons, cost and receipt lineage remain controller reports. The private exports needed to run pool_gate.py are still unavailable here.

## Next experiment

Until then, use joint527.py, direct527.py and zero527.py to test a receiver-only rule without preselected block indices. Start with 5271201 and 5271202 and the exact 5270901, 5270902, 5270904, 5271203 and 5271204 controls. At every nonweak pass disagreement with zero measured delay in an existing delivery, record the alternate margin and both direct quadratic winners before reading labels. Require the original and projected-enlarged winners to agree and the winner to occur in the refined and projected lists. Cross the alternate-boundary requirement and the one-change limit independently. For a partial final block preserve every nonpayload bit including the observed EOM prefix. Replay all selected edits together and individually and verify WID, EOM position, neighboring payload and stock output on every veto. If safe on diagnostics, freeze before fresh disjoint fade, noise and payload tests with paired single, dual and null controls. Require activated independent gains without exact loss, new wrong delivery, worsened block or null acceptance. Retain the 4806902 repair, marker controls, five regressions, four 471 repairs and 4710427. Reserve large panels for Sindri.
