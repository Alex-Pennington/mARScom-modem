# 628 — marker-free near-EOM controls show no spontaneous early EOM

**Decision: reject the specific near-marker corruption hypothesis on this panel, not the underlying integrity risk.** C85/I09 remains open, no candidate. Frozen before outcomes at [b9f0b87](https://github.com/Alex-Pennington/mARScom-modem/commit/b9f0b871cf10b143c34f5c43e599c975ef14bc6f), [protocol](near628-plan.md), [generator](near628.cpp), [driver](near628.py). Source tree e5482b48a1befb31be1d54cd924668e69f59e305; public current #85 overlay ad396a85845cb1086dffee2773a78ac96a24eb94 applied only in scratch. GCC 14.2, Python 3.12, Linux x86_64. No new production change, no #85 reference panel replay.

## Observed outcome

24 signal waveform observations, 2 nulls, four independent seed groups. 26/26 trace-off/on full output byte identity; additionally all 26 matched a separately built *unmodified* comparator (original #85 overlay, uninstrumented channel). SHA256 of full deterministic stdout (not raw audio) for all three: 0b5f3d595daa7f337543d334ea1d289a53c2d38fe3a5ce96881658386439fc06. All eight triplets have identical actual fading/noise draw fingerprints and calibration scale, fixed 76,800 samples. Near1 and near8 identical source payload except targeted marker neighborhood, same leading prefix and actual next payload, same following position; short has a legitimate earlier next position. Changed TX waveform, not identical audio between variants. High-SNR AWGN 100 dB is the ideal comparator, not same faded signal. Native simulator expression order retained, so no cross-architecture equivalence asserted (R14).

| Arm | Ideal first exact clean /4 | Noisy first exact clean /4 | Noisy following exact clean /4 | All first raw exact /8 |
|---|---:|---:|---:|---:|
| Near1 (true 7680 bits) | 4 | 2 | 2 | 8 |
| Near8 (true 7680 bits) | 4 | 2 | 2 | 8 |
| Real short (true 1024 bits) | 4 | 3 | 2 | 8 |

All 12 ideal following reports exact clean. Total first raw exact 24/24, delivered exact clean 19/24; all 20 observed following reports raw exact, 18/24 clean exact, four missing. Zero wrong clean or extra reports. Both nulls no reports/EOM. No paired clean first or following gain/loss between near1 and near8 (same outcomes in all eight conditions). Actual selected pass B all 44 reports; literal raw EOM replay matches 44/44. All selected bits through each true EOM exact; near1/8 actual selected distances remain one/eight on all 16 long firsts. No earlier marker in any intended long or in the untruncated selected stream. Not a statistically powered prevalence estimate; no bit errors at the deliberately near marker to discriminate competing mechanisms.

Five noisy first quality rejections and two noisy following quality rejections are exact raw (not losses caused by this diagnostic). 6280103 Poor36: both longs fail probe signs (4/30, 5/30; near1 also block1 soft .000161618 > .00015). Same legitimate short first clean but differently timed following absent. Both long following reports fail probe-sign and quality (SNR 15.436 dB; soft .00244717). 6280104 Poor30: near1 B1 soft .00190999 and signs 4/30; near8 B0/B1 soft .00031618/.00192177, B0 16.764 dB; short 15.656 dB and soft .00058970, all respective gates fail. All three following reports absent. No threshold relaxation: prior gate experiments show harmful overlap. Five first raw-exact-but-rejected cases and four missing following cases extend existing confidence/recovery mechanisms, not new false-clean residuals.

## Reproduction

From frozen public research branch commit, C++17/GCC 14.2 and Python 3.12, no private files or credentials:
```sh
o=$(mktemp -d)
python3 -B tests/sindri/85/near628.py "$o" all
mkdir "$o/plain"
cp -a third_party/m110b-appc/src "$o/plain/src"
sed -e 's|a/third_party/m110b-appc/src/|a/|' -e 's|b/third_party/m110b-appc/src/|b/|' tests/sindri/85/current.patch | (cd "$o/plain/src" && patch -p1 --batch --fuzz=0)
g++ -std=c++17 -O3 -pthread -I"$o/plain/src" -Ithird_party/m110-modem/src "$o/plain/src/"*.cpp tests/sindri/85/near628.cpp -o "$o/plain/native"
"$o/plain/native" all > "$o/plain/out" 2> "$o/plain/err"
cmp "$o/plain/out" "$o/all-off.out"
```
All outputs/trace decisions must match on a given environment; cross-platform compare per-case waveform/draw hashes before outcome comparisons. No candidate, no Pi submission; preserve all 49/25/21 and current protections. 30 earlier tracked residual observations plus original seven remain unchanged. Next bounded distinct A84: exact 1200S rejection and 2400S missing EOM from #89 paired controller report, independent public fixture recreation and native pre-cut/quality attribution, fresh disjoint controls. I09 revisit only when actual marker-free erroneous decoded marker occurs (e.g. a preregistered controlled RF-free impairment that produces genuine wrong decoded bits); do not repeat 628 or earlier intentional marker panels.
