# HF primer paired receiver experiment

Offline BPSK trials from section 12 of the December 2026 HF Channel Equalisation Primer. Compare the unequalised channel, seven-tap ZF and seven-tap MMSE on identical samples at 10, 16 and 20 dB.

CPython 3.13.5 and NumPy 2.2.4 on Linux AArch64 (under QEMU) reproduced `expected.json` byte for byte. Run the reference check from this directory with that environment.

```sh
/usr/bin/python3 -I reference.py > ../reference.json
cmp expected.json ../reference.json
```

Build with a Python environment that has pip and access to PyPI. The builder downloads the hash-pinned CPython 3.13 AArch64 wheel and bundles NumPy under `pylib/`, excluding test directories.

```sh
python3 -I build.py
sha256sum ../worker.zip
```

On a Linux AArch64 worker with CPython 3.13, run from the extracted ZIP directory. No network access or system NumPy is needed.

```sh
out=$(mktemp -d)
/usr/bin/python3 -I trial.py 10 20261218 "$out"
/usr/bin/python3 -I verify.py 10 20261218 "$out" 0
```

The reference uses augmented least squares and sliding windows to calculate the expected counts for all 96 cases. Keep the fixture under review. The worker bundle excludes the build and reference programs. The cluster packet lives under workloads/mars-suite/hf-primer in greybeard-pi-cluster. No RF or modem integration is required.
