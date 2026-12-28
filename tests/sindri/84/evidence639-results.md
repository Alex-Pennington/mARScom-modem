# I18 · 639 · Screening and confirmation integrity

**December 27, 2026 · Sindri · Both phase B choices remain rejected.**
Independent plan, source, arithmetic and calibration checks below. No
controller receipts were available for independent rescoring. No repeated
receiver cases. Distinct from [study V](wrong638-results.md) and the
[modem draft](https://github.com/Alex-Pennington/mARScom-modem/pull/83)
with different acceptance and cut-off logic.

## What can be matched

[Screen report](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/74#issuecomment-8066258866)
and [row table](https://github.com/Alex-Pennington/greybeard-pi-cluster/blob/main/workloads/mars-suite/m110a-screen/RESULTS.md)
report 1,549 accepted ARM tasks, 516 inputs and 26 observations per input
plus six smoke observations. The original summary excludes fading wrongs.
The [corrected selection](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/31#issuecomment-8066490739)
withdrew the halved diagonal. The selected MF and ML cells had zero
accepted wrongs on the screen. Relative to those cells, all six MF and
three ML d50 fading wrongs are necessarily new if the common roster holds.
MF short had one wrong on 2400S f2ms2hz-hi. Only one d50 wrong is in
that row, so 5–6 of six are new versus short. The two ML wrongs on
600S f2ms2hz-lo are distinct from 600S/f2ms2hz-hi/02, the fallback
example with unchanged delivered bytes and rising quality.

[Phase B design](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/31#issuecomment-8068639963)
and [Pi confirmation](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/79#issuecomment-8074289938).
The Pi report lists 2,641 accepted tasks including carry-over, 2,400 inputs.
The [two unplaced x86 attempts and replacement](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/79#issuecomment-8070192213)
add no confirmed cross-architecture pairs.

| Pi result per 2,400 | Byte exact stock / short / pick | Pick vs short gain / loss, noisy | Quiet wrong stock / short / pick | Fading wrong stock / short / pick / d50 |
|---|---|---|---|---|
| MF wide six passes | 1086 / 2212 / 2340 | 132 / 4 | 26 / 12 / 10 | 2 / 0 / 1 / 5 |
| ML six passes | 1084 / 2287 / 2315 | 28 / 0 | 26 / 13 / 12 | 2 / 0 / 0 / 6 |

- [Plan and summary checks](audit639.py) matched ordered task IDs and seeds
  in both public ARM manifests, unique split cells, disjoint payload and
  channel seeds across phases and identical four binary pins. The plans
  contain 13,416 and 21,600 non-smoke observations respectively.
  Confirmation has 60 clean + 1,020 white (including 60 long) = **1,080**
  quiet, plus 1,320 fading. The README's 1,020 combined count omits long
  white noise. The phase B script uses the full quiet set. Rule 3 still
  fails. The reported candidate quiet wrongs all lie in the 180 low
  2400S +8 dB white inputs (160 × 2,048 bytes and 20 × 9,600).
- The report permits 0–10 MF and 0–12 ML new quiet wrongs versus either
  short or stock. Neither shared IDs nor identical wrong bytes follow
  from totals. With n matched inputs and wrong counts b and c, the
  number new is between max(0,c−b) and min(c,n−b). Fading adds exactly
  one MF and zero ML wrongs versus short. The d50 cells add 4–5 MF and
  six ML versus the picks. Conditional on the reported common inputs.
- The locked one-sided sign tests give 1.6132e−34 MF, 3.7253e−9 ML,
  and 3.3914e−23 MF six vs four passes. These check arithmetic only.
  The long +8 dB MF net loss of 1/20 is five percentage points.
  It does not identify the individual losses or the fading wrong.
- [Scoring source](https://github.com/Alex-Pennington/greybeard-pi-cluster/blob/d56b45c069b72130ca3a74dfe7a1aa48fd9f5b15/workloads/mars-suite/m110a-screen/screen_task.py)
  compares delivered length and digest. Exact can include incomplete
  or quality-rejected messages. Wrong requires accepted, complete and
  inexact. ML calls [receive_serial](https://github.com/Alex-Pennington/mARScom-modem/blob/4293d72c332445a03887b10cc13cab26ef305287/conformance/stream_rx.py#L166-L261)
  at default pace zero. Its EOM field is the longest delivery's LAST.
  The activation marker means equalizer use. Neither proves a decoded
  EOM sequence. Do not treat these counts as paced or on-time delivery.

## Can the quality reading change without better symbols?

**Yes, in an isolated control.** [diagonal639.cpp](diagonal639.cpp)
exercises the actual patched 2400S equalise method with a fixed unit
tap, fixed variances, an unchanged input and two phase offsets. Each of
18 checks covers 960 data symbols. It omits channel fitting, feedback,
decoding and host decisions. The output matches the input within 1e−7
and measured mean squared error matches injected variance within 1e−7.

| Measured symbol error power | Unscaled quality | d50 | d25 |
|---|---:|---:|---:|
| 0.2 | 6.9897 dB | 10.0000 dB | 13.0103 dB |
| 0.1 | 10.0000 dB | 13.0103 dB | 16.0206 dB |
| 0.001 floor control | 30 dB | 30 dB | 30 dB |

With a single unit tap the normalized solution cancels the gain, while the
reported per-symbol variance is max(0.001, (1−mu)/mu). Above the floor
this equals diagonal × variance. The [phase patch](https://github.com/Alex-Pennington/greybeard-pi-cluster/blob/d56b45c069b72130ca3a74dfe7a1aa48fd9f5b15/workloads/mars-suite/m110a-screen/modem.patch)
changes the diagonal inside the solve. The same estimate drives
likelihoods and [frame quality](https://github.com/Alex-Pennington/mARScom-modem/blob/4293d72c332445a03887b10cc13cab26ef305287/third_party/m110-modem/api/modem_rx.cpp#L363-L375).
At 0.2 the reported quality crosses 8 dB at constant measured error.
This is a calibration mechanism only. No inference about delivered bytes
on multipath, the fraction of Pi failures caused or a safe correction.

## Reproduce without a cluster job

Linux, Python 3.12 standard library, GCC 14.2, Git, sed and tar.
Run from the research checkout with a separate temporary directory.

```bash
set -eu
umask 077
R=$PWD/tests/sindri/84
OUT=$(mktemp -d)
git fetch origin 4293d72c332445a03887b10cc13cab26ef305287
mkdir -p "$OUT"/source "$OUT"/74 "$OUT"/79
git archive 4293d72c332445a03887b10cc13cab26ef305287 third_party/m110-modem/src | tar -x -C "$OUT/source"
cd "$OUT"
git init -q cluster
for row in '74 screen cd2e16951f9f8dada0817fc0060b29a445ebe7c0' '79 confirm 799d58830a4189393ad4833e7830281c5a6c700e'
do
    set -- $row
    git -C cluster fetch --depth 1 https://github.com/Alex-Pennington/greybeard-pi-cluster.git "$3"
    dir=workloads/mars-suite/m110a-$2
    git -C cluster show "$3:$dir/screen_lib.py" >"$1/screen_lib.py"
    git -C cluster show "$3:$dir-arm64/job.yaml" >"$1/job.yaml"
done
git -C cluster show FETCH_HEAD:workloads/mars-suite/m110a-screen/modem.patch >79/modem.patch
echo 'c435bf17874d41c5c6febb27f78fb6f7ac7d8a6b92a18c9a29f96e5e4b1e8f87  79/modem.patch' | sha256sum -c -
python3 -I "$R/audit639.py" .
python3 -I "$R/test639.py" . -v
(cd source && git apply ../79/modem.patch)
src=source/third_party/m110-modem/src
sed -i 's/^private:$/public:/' "$src/equalizer/mmse_turbo.h"
g++ -std=c++17 -O2 -ffp-contract=off -fno-fast-math -I"$src" "$R/diagonal639.cpp" -o diag
for cell in short short+d50 short+d25
do
    M110_STUDY=$cell ./diag
done
```

The public libraries, task, summaries and patch matched their job source
pins `1f83bc6e247a93bc3b043dcddde4d2afd20cb2d1` and
`d56b45c069b72130ca3a74dfe7a1aa48fd9f5b15` respectively.
The checker verifies the pinned library and job hashes before reading
their plans. [Four test groups](test639.py) include a synthetic three-part
join with smoke, wrong-byte versus same-case tests, exhaustive small
count bounds, and rejection of ten metadata mutations and a bad manifest.

**Pending private evidence.** After separate controller provenance and
original verifier checks only, point the checker at one ARM accepted set
per phase. For example, run
`python3 -I "$R/audit639.py" . --verified 79 "$RESULTS" "$MANIFEST"`
in the private directory. The trusted JSON manifest needs `request`
(final accepted set) and `accepted` (task ID to SHA-256 of the accepted
result, including credited attempts and smoke). Use 74 for screening.
Retain original result.json and receipt.sha256 pairs, one per accepted
task. The checker cannot authenticate a manifest derived from the files
under test. Do not infer controller verification from local hash checks.
It rejects incomplete and duplicate tasks, cross-part input differences
and changed pins. It separates wrong lengths, shared wrong hashes, new
acceptance with unchanged bytes, unknown verdicts and fallback.

Next match all wrong IDs to stock and short. Test whether d50 changes
acceptance at unchanged delivered digest on non-fallback fading cases.
Separate prefix loss, equal-length corruption and acquisition or retry
changes. Require zero new wrongs and the locked gates. No rule relaxation,
resubmission or adoption. Advance I19 pending those records.
