# HF Phase 2 | Two-path equalisation under fading

This offline follow-up to greybeard-pi-cluster #21 and #25 tests bit errors and decision feedback on matched samples. It has no radio interface. See the two cluster manifests under workloads/mars-suite/hf-phase2-{arm64,x86}. This is a research simulation inspired by the HF Channel Equalisation Primer §§2.3–2.5, 4.2–4.4 and 12. It does not implement a complete modem or certify a standard.

## Reproduce

Run in experiments/hf-phase2. The worker and verifier use CPython 3.12 or 3.13 with the standard library. Only reference.py needs NumPy (reference fixtures generated with Debian CPython 3.13.5 and NumPy 2.2.4 on x86-64). It shares signal generation and encoding with the worker, then solves an independent dense least-squares formulation and decodes residue classes separately. Never regenerate expected.json to accept a failed trial without investigating.

```sh
set -eu
tmp=$(mktemp -d)
python3 -B reference.py > "$tmp/reference.json"
cmp "$tmp/reference.json" expected.json
python3 -B test.py --all
python3 -I build.py "$tmp/hf-phase2.zip"
sha256sum "$tmp/hf-phase2.zip"
python3 -I trial.py d1/f5/s4/r0 202612325040 "$tmp"
python3 -I verify.py d1/f5/s4/r0 202612325040 "$tmp" 0
```

## Model

At 2,000 symbols/s, independent ±1 symbols drive two independent equal-mean-power complex Rayleigh paths. For each path, sum 64 complex Gaussian coefficients of power 1/128, each rotating at a zero-mean Gaussian frequency with standard deviation fd/2. The nominal Doppler width fd is 2σ. Sample the path every 10 ms and linearly interpolate. This finite spectral approximation to the single-component Watterson model has random realised power and spectrum. It excludes magneto-ionic splitting, oscillator offsets, fractional delays and impulsive noise. The delay parameter is excess path separation. Unit ensemble symbol energy sets the complex AWGN variance to 10^(−Es/N0[dB]/10), split equally over I and Q. No per-trial gain normalisation.

Generate 65,536 scored bits and 3D guards on either side, with D the delay in symbols. Draw bits, noise, first path and second path from separate Python Random streams seeded with 4s through 4s+3. Use random() and Box–Muller for Gaussian pairs. Each cell has eight seeds. Integer seed s = 202612220000 + 100000D + 1000F + 10S + r, with F ten times fd in Hz, S in dB and r in 0…7. Both architectures and every repeat use the same inputs.

Every 20 symbols take the exact channel at the block start, then hold it for the block. This is an idealised snapshot with ageing, without pilot estimation error. The raw slicer matches the first path. The five-sample filters use observations at offsets −2D, −D, 0, D, 2D, introducing 2D symbols of lookahead. The 6 × 5 convolution matrix places the delayed gain on the diagonal and the direct gain immediately below it. Fit a unit target at row 3 (zero-based) by least squares for finite-length ZF or with noise-power ridge loading for complex linear MMSE. Slice the real part at zero. The causal DFE subtracts the estimated echo of its own decision D symbols ago, initialised from D known guards. The genie control substitutes the true delayed bit. Record DFE-only errors (propagated), genie-only errors (rescued) and the longest contiguous DFE error burst. These measure feedback effects under unequal latency, with no FEC.

## Analysis

Export only winning result.json files under ROOT/TASK_ID/result.json. Run `python3 -B summary.py ROOT [OTHER_ROOT ...] > cells.csv` on the private analysis host. Each additional complete root must match the first exactly. It contributes no additional samples. The script reports rates and paired ZF and DFE minus MMSE BER with approximate 95% Student t half-widths over eight trial differences per cell (7 df). A positive difference favours MMSE. The intervals are descriptive, unadjusted for 64 cells. Zero observed differences cannot establish equivalence. Report task runtime and RSS from the controller separately by architecture. No per-receiver timing is inferred from a paired task.

