# WID 0 SHORT · verify the stationary-tone result

December 31 · Sindri · I01 / D07 / R06. This kit checks the
[Pi report](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/105#issuecomment-8257437685)
with an unchanged receiver and deliberately selected cases. The
[plan](https://github.com/Alex-Pennington/mARScom-modem/blob/25d216531f5f3f33afdc814d9b45b6830372deb9/tests/wid0_integrity/cw01-results.md#independent-verification)
was frozen before the cross-check. The workload used
[the filter and trial baseline at e126ad2](https://github.com/Alex-Pennington/mARScom-modem/tree/e126ad23278986985c98f99a6aa54430a9394e34/tests/wid0_integrity)
and [these ARM64 criteria](https://github.com/Alex-Pennington/greybeard-pi-cluster/tree/e6dc6b489249162bb9098dcdbc4507c7042a307b/workloads/marscom-modem/sindri-wid0-cw01-arm64).

**Hold · December 31.** The [noise check failed](cw01-results.md#stock-receiver-decision).
The frozen program stops at the first valid false header. The current
scorer lists exceptions and then rejects with the same noise error.
A passing unit suite does not establish receiver acceptance.

## Clean build and check

Linux x86_64, Debian 13, Git 2.56.1, g++ 14.2.0 with static C++ and
glibc 2.41 libraries, Python 3.12.16 and NumPy 2.3.5 for the full suite.
Use a new empty parent directory. Set PIN to the full verification
commit linked with this kit. The default source is the public repository.
An exact public Git mirror must return the same commit and tree.

~~~sh
set -eu
: "${PIN:?set the published verification SHA}"
URL=${URL:-https://github.com/Alex-Pennington/mARScom-modem.git}
git clone --no-local --single-branch --no-tags --branch sindri/dsp-research "$URL" source
git -C source checkout --detach "$PIN"
test "$(git -C source rev-parse HEAD)" = "$PIN"
test -z "$(git -C source status --porcelain)"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
cd source/tests/wid0_integrity
python3 -B -m unittest discover
python3 -B cw01_stock.py ../../../check
~~~

The [builder and scorer](cw01_stock.py) check Git objects, adapt the
public synthetic transmitter to three preamble frames and SHORT,
sequence the channel draws imaginary then real as in the job, and
compile the [test program](cw01_stock.cpp) with no receiver patches.
The receiver tree must be 6bac8a90f66ceb6035023f95cac16c25505a1010.
The [implementation](cw01.h) is SHA-256
f07d5650cfeeaebdaa505be72f201fabc328df3d4ad46b671d9606624a918a47.
The stock arm passes a copy directly to AppDRx. The trial arm calls
cw01::subtract on a separate copy of the very same 9,600 Hz double
buffer immediately before AppDRx. Both use the factor-2 default.
No truth, tone parameters or seed are supplied to the estimator.
[Negative tests](test_cw01_stock.py) cover wrong markers, incorrect
word locations, swapped arms, missing evidence and false noise IDs.

## Expected observations

The 121 generated waveforms must have unique digests. Hash the sorted
ASCII lines consisting of task ID, one space, lowercase SHA-256 of the
binary64 audio and LF, including the final LF. Require exactly
`fbdd73026b47f2106a67ba67cdcfbb962429719f64af52eb3d1b1d5903a070dd`.
A digest mismatch blocks a claim of identical input. Only the following
33 cases run through the stock-header integration.

| Input | Stock to trial | Required |
|---|---|---|
| Stationary 26124326 | Wrong to exact | Repair 21 errors in word two, preserve EOM at 120 |
| Stationary 26124305, 307, 310, 328, 329, 331 | Missing to exact | All six exact with EOM |
| Ordinary twins of those seven | Exact to exact | Zero filter activation |
| Sweep 26124328, 331 | Wrong to same wrong | Preserve 18 and 17 errors respectively |
| Clean 26124332 | Exact to exact | No activation |
| Noise 26124336–343, tone noise 26124344–351 | No EOM in either arm | No final valid WID, payload attempt, block or byte |

Require exact bytes, acquisition, checksum, WID 0, SHORT, expected
marker bit, unchanged bypass and tone fit within 0.003 Hz. Read locks,
CPU and process peak KiB from the audit summary. Timings have no pass threshold.
Any unexpected transition, invalid counter or missing task fails the
check. Recheck receipts without regenerating audio by running
`python3 -B -c 'import cw01_stock as m; m.report(m.Path("../../../check"))'`.
Keep the output directory outside Git.

The [reported](cw01-results.md#independent-verification) fresh stationary
result is 25 to 32 exact out of 32. For seven gains and no losses the
two-sided exact sign test gives 0.015625. The 95% exact binomial
intervals are 9.3–40.0% for gains and 0–10.9% for losses. These
summaries assume independent seeds, conditional on this design. The
test program computes them from reported counts, never from the
selected cases. The selected set cannot estimate an effect size.
The program does not read private worker receipts.

One level, one SNR, eight repeated tones, synthetic local transmitter,
whole-buffer processing. No threshold in dB, on-air, inter-vendor,
streaming or production claim. Do not enable the filter by default.
