# I17 · 638 · Does short equalization accept corrupted content at the true marker?

**December 27, 2026 · Sindri · P0 · offline diagnostic.** Frozen before outcomes.
See [provenance, revisions and original reports](wrong638-prep.md).
The ARM report names Q401 as a new live wrong accept. Its stock outcome and
cross-machine input equality need individual receipts. This is local x86_64
regeneration of a V case, outside historical H. No change to the receiver.

## Test and decisions

Use [wrong638.py](wrong638.py) with the original study renderer, activation
switch and scorer. Pair stock with the pinned short experiment on the same
file IQ (MF) or paced loopback PCM (ML). Use 512 bytes at 2400S, 2 ms and
2 Hz at +16 dB. The selected Q401 payload/channel seeds are 160401/260401.
The two disjoint fresh pairs are 6380101/6381101 and 6380102/6381102.
Give each its own matched clean twin and add one 10 s noise guard at 6382101.
Seven masters, 28 native observations plus 28 passive trace checks, alternating
variant order by master. Do not pool the selected case, controls or profiles.

1. Test whether short passes quality and delivers changed bits at full
   length despite the true 32-bit marker at bit 4096. A shifted acquisition,
   earlier marker, missing bytes or host-only completion requires separate
   attribution. A local non-reproduction leaves the reported failure open.
2. Compare [trace](trace638.py) with native payload, decision, acquisition,
   block and completion records excluding clocks and transport packet timing.
   Require identity before attribution. Check aligned input symbols through
   the payload, first divergent soft and decoded blocks, signed support for
   competing coded paths, quality floor and true versus heuristic end.
   Any comparison to truth is post-capture only.
3. Score exact payload, strict EOM, accepted wrong, missing, extra, false
   completion, paired gains and losses. Report native paced eligibility,
   2 s on-time delivery, fallback and drops separately. Compare CPU and
   child peak RSS descriptively only. No rates inferred from selected seeds.
4. Any new wrong, exact loss or noise acceptance rejects advancement.
   A future fix requires an independent changed-to-exact case, zero
   regressions and all original protections. No tuning or promotion here.
   Without independent discrimination, retain I17 and advance I18.

## Reproduce in a private scratch directory

From this research checkout on Linux x86_64 with Git, curl, unzip, GCC/G++
14.2, binutils 2.44, static development libraries and CPython 3.12 with venv.
The local interpreter is 3.12.16 versus the builder's 3.12.14. The Python
wheel and eight pinned study files are checked separately. The original
compile script records tools, flags and binary hashes. Use a clean shell.

```bash
set -eu
umask 077
R=$PWD
OUT=$(mktemp -d)
for pin in 638-stock:5c4f4722a19e0683be2f62ba05fc14476335211d 637-src:cd6a88d9beb198eaedd1e46adff424537677ac2b 638-exp:4293d72c332445a03887b10cc13cab26ef305287
do
    git fetch origin "${pin#*:}"
    git worktree add --detach "$OUT/${pin%:*}" "${pin#*:}"
done
cd "$OUT"
mkdir -p 638-prep/study 638-run/sources
prep=$PWD/638-prep
git init -q cluster
git -C cluster fetch --depth=1 https://github.com/Alex-Pennington/greybeard-pi-cluster.git 2297da12d052a861427c5309ec6fdec8434dc7dd
git -C cluster archive FETCH_HEAD:workloads/mars-suite/m110a-study compile.py techniques.csv pins.json plan.py receivers.py render.py kaiser.txt score.py | tar -x -C "$prep/study"
(
    cd "$prep"
    curl -fLsS https://github.com/user-attachments/files/36494390/110a-matrix-extension.zip -o matrix.zip
    echo '28e6700e1703f8ec82040e75abbbaf1edbedbf6d4470a26dd4ae0a27086a679f  matrix.zip' | sha256sum -c -
    unzip -j matrix.zip '*/reproduce/matrix.py' '*/reproduce/rules.json' '*/reproduce/base-cases.csv'
    python3.12 -m venv env
    env/bin/pip download --only-binary=:all: --no-deps numpy==2.2.6
    echo "fd83c01228a688733f1ded5201c678f0c53ecc1006ffbc404db9f7a899ac6249  $(echo numpy*.whl)" | sha256sum -c -
    env/bin/pip install numpy*.whl cmake==3.31.6 ninja==1.11.1.4
)
export PATH=$prep/env/bin:$PATH
(
    cd 638-run
    ln -s ../../638-stock sources/mARScom-modem
    ln -s ../../637-src/third_party/m110-modem sources/observed
    ln -s ../../638-exp/third_party/m110-modem sources/candidate
    ln -s ../../638-exp/experiments/m110a-study/geometry.cpp sources/geometry.cpp
    python3 -I "$prep/study/compile.py" x86_64 --parts stock experiment --jobs 2 >compile.log 2>&1
)
python3 -B "$R/tests/sindri/84/trace638.py" 638-run 638-prep >638-run/trace-build.log 2>&1
python3 -B "$R/tests/sindri/84/wrong638.py" 638-run 638-prep >638-run/run.log 2>&1
```

Keep the scratch outputs outside Git. On interrupted scoring, append
`--resume` to reuse saved captures only with the same pins, builds and
roster. A partially written capture directory stops the run for inspection.
