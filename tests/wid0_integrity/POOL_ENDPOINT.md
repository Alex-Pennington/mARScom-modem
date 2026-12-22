# Native Sindri study 01 · WID 0 SHORT endpoint-confirmed recovery

The WID 0 integrity replay was an architecture check of a rejected veto. This experiment assigns signal generation, filtering, synchronization, path estimation, trellis search and full paired decoding to the pool. Run exactly one reviewed primary per target, no soak. Scope remains synthetic modem DSP in one nominal 3 kHz channel. No radio, devices, network, services, hardware or default changes.

## Frozen decision

Native stock factor 2 versus P, which rejects a proposed recovery overwrite when its normalized residual on held-out symbols does not improve, and L, which accepts P's complete decision only at a common endpoint and otherwise retains stock. L is the primary candidate. Its rule uses only the two receiver EOM flags and bit indices. Derive L from the same two worker outputs. No oracle or seed tuning. P is diagnostic. For L, full offline dual execution is a reference implementation, not a deployable latency claim.

Require explicit EOM, SHORT WID 0, exact end position and every payload byte correct. All other deliveries are wrong. Missing EOM is missing. Report acquisitions, identifications and all transitions, including missing-to-wrong, not just net differences. No explicit delivery veto. A clean end marker alone cannot establish integrity.

## Design and inference

Use CI source cfe6fb9130ac96556e3358390fef26f396f9be6f and run 51035953241. Each architecture has one 432-bit smoke, 699 batches of 16 disjoint cases and nine matched batches of 16. The 144 bridge seeds start at 5000000. They are for cross-build diagnostics only. ARM64 main seeds 4800000–4811183 and x86_64 4900000–4911183. Batch-0000 on x86 was exercised locally for pilot timing and is excluded from confirmatory analysis. Keep all receipts and disclose pilot outcomes separately. One seed per synthetic burst, paired arms on the same audio, order balanced across replicates. No reruns for significance.

- Each target runs 10,368 weak two-path cases. Cross −5/−3/−1 dB SNR referenced to 3000 Hz, secondary taps at 0.5/1/2 ms rounded at 9600 Hz, −6/0/+6 dB delayed power relative to direct, 0.5 Hz Gaussian Doppler, 300–2700/450–2550/300–2350 Hz eighth-order edges, +75 Hz/+20 ppm and −75 Hz/−20 ppm. 64 independent seeds per cell before pilot exclusion.
- Per target add 432 +8 dB dual controls, 288 weak single fading cases and 96 filtered noise-only controls. Null rows have no transmitted message. Do not infer offset response from their labels.
- Primary pooled paired exact test on 20,720 fresh weak dual cases. Require positive net gains overall and on each architecture, two-sided exact sign p below 0.05, no new wrong delivery and no exact loss anywhere including controls, no null accept and no unexplained bridge differences. Cell breakdowns are exploratory. Report every failure. No release on this study alone. Require independent replication, CPU and memory qualification on a single-pass implementation and separate interoperability evidence.
- Report thread CPU, elapsed, peak process RSS, checked and rejected overrides. Include scheduled wall time separately. Preserve the reviewed toolchain and worker hashes. A receipt verifier checks task identity, structure, known-answer smoke and internal consistency. It cannot independently prove simulation correctness. Cross-check the bridge and audit unexpected changes.

## Operator and handoff

Run pool_build.py with the absolute source root from a fresh output directory using the reviewed workflow. Stage only attested endpoint.zip for that target. The workers call pool_worker.py and pool_verify.py as specified by the manifests. Results contain synthetic hex only. Keep result.json files and receipts outside Git. Export verified per-task directories by private route. From this analysis revision run python3 pool_report.py ARM_EXPORT X86_EXPORT. Check bridge discrepancies first, check all_cases and primary separately, inspect paired tables by cell. Repository review and controller approval precede dispatch. Do not repeat the earlier study.
