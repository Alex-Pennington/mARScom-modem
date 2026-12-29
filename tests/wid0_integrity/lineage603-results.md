# WID 0 · Independent export analysis · December 29

Sindri · P0 W39, R01, R02, I20, I01, I03. Keep L and the #34 veto
rejected. No workload repeat. [603h](adjacent603h-results.md) is a
separate experiment under [ARM64 review](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/101).
Its preliminary counts do not contribute here.

## Evidence and limits

[Release announcement](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/39#issuecomment-8197733960)
· [final requests](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/39#issuecomment-8020589229)
· [controller report](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/37#issuecomment-8020588955)
· [frozen design](https://github.com/Alex-Pennington/mARScom-modem/blob/5aecb54b4ee1d018245d029f54ecff6ba612c144/tests/wid0_integrity/POOL_ENDPOINT.md)
· [reviewed jobs](https://github.com/Alex-Pennington/greybeard-pi-cluster/tree/893fb0b922eae1df6c836be74f63992e7a1dcf67/workloads/marscom-modem).

Independently checked the archive, pinned manifest, four export digests,
1,468 result files and associated lineage entries. Checked request,
architecture, unique tasks and keys, arguments, bundle, result hash,
exit status, costs and unique receipt hash fields. The original ZIPs
are withheld. Their hashes cannot be recomputed. The index records one
successful ARM batch-0399 and exactly x86 batches 0000–0017 before fresh
smoke. Count each once. Retry history comes from the controller.
No worker waveform hashes were supplied.

| Request | Final ID | Accepted | CPU h | Sum task h | Peak MiB |
|---|---|---:|---:|---:|---:|
| #39 ARM64 | 1797937986617265974-5b62a1cffd6c | 709 | 18.302 | 18.424 | 27.41 |
| #39 x86_64 | 1797937986260701216-dab1de69df6b | 709 | 7.149 | 7.207 | 22.63 |
| #34 ARM64 | 1797931089092116697-a428b7824044 | 25 | 0.033 | 0.033 | 16.42 |
| #34 x86_64 | 1797933924071441297-f0e536f32359 | 25 | 0.009 | 0.009 | 23.11 |

Controller scheduled #39 request times were 28 and 54 minutes respectively.
The 12.55 h x86 span between accepted timestamps includes carryover.
Task costs include both arms. No single-pass speed claim.

## Frozen gate

[Gate](pool_gate.py) over [byte-preserving adapter](flat_receipts.py).
Stock to endpoint-locked L. E is exact, W wrong and M missing.
All 20,720 acquired. Stock and predictive P identified 9,075 ARM and
9,013 x86. The 108 gains are W→E. The only loss and new wrong are
the same ARM seed 4806902. P blocked one correction, leaving 17 errors
in zero-based block 2 at the correct 136-bit end. Net +0.5164 percentage
points, two-sided paired p = 3.39e−31. Both integrity and bridge failed.

| Primary | E→E | E→W | W→E | W→W | M→M | Exact stock → L |
|---|---:|---:|---:|---:|---:|---:|
| ARM 10,368 | 5,327 | 1 | 62 | 656 | 4,322 | 5,328 → 5,389 |
| x86 10,352 | 5,310 | 0 | 46 | 646 | 4,350 | 5,310 → 5,356 |

Other L transitions zero. Unlocked P alone also produced 12 M→W, 32
M→E, one E→M and two W→M. At −5/−3/−1 dB L gained 35/18/9 ARM
and 17/21/8 x86. The −1 dB 2 ms stratum absent from the bridge had
5 gains, 126 L wrongs and one P-only M→W in 2,304 pairs.

| Primary | Thread CPU seconds stock / P | Summed elapsed seconds | Peak process KiB | P blocked / checked |
|---|---:|---:|---:|---:|
| ARM | 29,753.59 / 29,758.86 | 29,931.25 / 29,936.58 | 13,904 | 447 / 657 |
| x86 | 11,643.01 / 11,652.13 | 11,706.31 / 11,714.63 | 23,176 | 442 / 653 |

Both smoke exact. Excluded x86 pilot L 5 E / 1 W / 10 M, no change.
Per architecture, 288 single-path cases gained two each, no losses.
All 192 nulls stayed missing. Strong controls below. Shared 144 separate.

**Hidden damage.** Among 1,302 primary W→W pairs, 296 changed bytes.
166 improved in bit count, 109 worsened, 21 tied. 282 added at least one
error. ARM 4802289 repaired all 25 errors in block 4 while damaging
20 previously correct bits in block 0. A net bit improvement can hide
a newly damaged word. Next trace the two overrides separately and
test their joint selection against unchanged words before any fix.

## Architecture diagnosis · preliminary

All shared settings and truths match. Of 59 divergences, 32 change
outcome and 27 only fields. The first differing stock field in report
order was identification 12, EOM 22, blocks 8, calls 8, proposals 1
or payload 8. Stock was exact only on ARM in 16 and only on x86 in 11.
One L gain on both, no unilateral gains. Both shared L wrong-to-wrong
cross-platform cases had different bytes, 76 differing bits total.

[Draw experiment](draw603.py) took the lowest shared ID per first
difference plus first agreeing EOM and no-EOM controls. On one local
x86 build, real-first matched ARM and imaginary-first matched x86 on
all normalized fields of both receivers for 5000002, 004, 008, 012,
018 and 083. Either order matched both on 5000000 and 001. Audio hashes
changed under generation on all eight. Replaying each fixed waveform
under the other setting preserved the full local result and trace, 16/16.
This supports draw order as a sufficient local explanation for six.
It does not prove historical waveform identity or isolate architecture
effects on the workers. Leave the other 53 unresolved. Require native
stage hashes and identical-input comparisons for attribution.

## Strong dual controls · preliminary mechanism

432 per platform. ARM L 417 E / 3 W / 12 M, x86 414 / 1 / 17.
All four wrongs have correct identification and end, identical stock
and P payloads and zero recovery calls. [Local trace](strong603.py)
used the above order per platform. Matched both exported normalized
outputs before comparing first-pass to rescored payload bits. Apply
the receiver's six-bit circular rotation and reconstruct delivered
bytes before attribution. Controls are the first exact same-setting
case with zero calls in each cell.

| Wrong seed | Block | First → rescored errors | Exact control |
|---|---|---|---|
| 4810427 | 1 | 19 → 7 | 4810535 |
| 4810483 | 3 | 0 → 25 | 4810375 |
| 4810561 | 5, 6 | 0 → 21, 0 → 11 | 4810453 |
| 4910396 | 2, 3 | 0 → 22, 0 → 21 | 4910504 |

All four controls had zero payload errors at both passes. Rescoring
damaged five previously exact words on three replays. 4810427 already
failed upstream. P never acted. No blanket first-pass fallback.
Next compare held-out symbol evidence of first versus refined words,
including a disjoint set where refinement repairs the first pass.
Reject if it damages any exact or repaired word. Preserve the weak stop.

## Earlier study #34

[Report](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/34#issuecomment-7946673599).
Both smokes exact. All 384 case records match across architectures,
including input digests after removing architecture. The complete
16-cell summary equals local-screen.json. At −3 dB (336), f4/f2/guard
exact 212/271/249 and wrong 29/12/4. All 48 strong exact. Of 30 vetoes,
f2 exacts came from 10 f4 exact, 9 missing and 3 wrong. Vetoed f2 wrongs
came from one exact, six missing and one wrong. Both f4 losses under
f2 were short-1. 4540003 became missing, 4540020 wrong then vetoed.
4540019 went missing → wrong and survived the guard. Cell risk fails.
This resolves [641](bounds641-results.md) pairing uncertainty. It checks
exported decisions and hashes, without regenerating the soft inputs.

## Reproduction

Linux x86_64, Python 3.12, GCC 14.2 with static C++17 support. From
the repository root use a fresh directory outside Git. Download the
[released ZIP](https://github.com/Alex-Pennington/greybeard-pi-cluster/releases/download/wid0-exports-2026-12-29/wid0-exports.zip)
as archive.zip there and set D to its absolute directory. Keep all working files private. No export scripts
are executed.

```sh
export PYTHONPATH="$PWD/tests/wid0_integrity"
export ROOT="$PWD"
cd "$D"
echo '38bc1383b8e6186cf4771afc876845d5d302d047de4d206a9dc43479bd583319  archive.zip' | sha256sum -c - &&
  python3 -m zipfile -e archive.zip .
python3 -B -m unittest test_lineage603 test_flat_receipts test_bridge726 test_pool_gate test_payload_audit
python3 -B "$PYTHONPATH/lineage603.py" "$PWD/wid0-exports"
python3 -B -c 'import generate,predictive_panel,order523,os,pathlib; generate.build(pathlib.Path(os.environ["ROOT"])); predictive_panel.build(); order523.build()'
python3 -B "$PYTHONPATH/draw603.py" "$PWD/wid0-exports"
python3 -B "$PYTHONPATH/strong603.py" "$PWD/wid0-exports"
```

The final two diagnostics are selected mechanism checks. No screening
credit, significance test or new pool request follows from them.
