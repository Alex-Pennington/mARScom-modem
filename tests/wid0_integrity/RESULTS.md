# Local WID 0 integrity decision · 2026-12-22

**Reject the stability veto.** Keep the current factor 2 receiver unchanged. On SHORT at +75 Hz, 0 ppm, −3 dB the veto left 1 wrong delivery out of 24 versus 0 for factor 4. The predeclared cell criterion failed despite aggregate improvement. Do not tune on this validation panel.

[Source](https://github.com/Alex-Pennington/mARScom-modem/tree/dca8e9586885960c457e2ebf9ec98e56e0521f5b/tests/wid0_integrity) · [Aggregate and cell results](local-screen.json) · [QTH intake #33](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/33)

| −3 dB across 336 pairs | Exact | Wrong EOM | Missing | Veto |
|---|---:|---:|---:|---:|
| Factor 4 control | 212 | 29 | 95 | 0 |
| Factor 2 default | 271 | 12 | 53 | 0 |
| Factor 2 with stability veto | 249 | 4 | 53 | 30 |

Factor 2 recovered 61 exact cases and lost 2 versus factor 4. The paired gain was 17.56 percentage points (95% seed bootstrap interval +10.12 to +26.19). Wrong reports fell by 17 net, although 8 were newly wrong and the interval for the change reached zero. Relative to the default the veto discarded 22 correct deliveries while stopping 8 wrong ones. All three arms delivered all 48 +8 dB controls. No acquisition disagreements. Confidence intervals treat repeated observations by seed as one cluster. Pilot results do not certify field integrity.

This is a local x86_64 synthetic panel. The full native frontend ran on the build host. Both targets replay fixed first-pass observations and native final bits. All 384 paired cases passed local parity checks. Bundle SHA-256 `19f1d746c41fefde737674bc56593ad99e2c27a4182d6e3af4c1f954baebf8bb`. Both manifests passed the general runner loader. The x86 staging manifest, known-answer task, corrupt result rejection and wrong-target checks passed locally.

At checkpoint, cluster review is pending. No verified remote receipts or measured ARM costs yet. On merge request one primary for each architecture, reconcile exports by seed as described in README, and inspect resource receipts before declaring reproducibility. Next investigate stable wrong codewords on independent inputs, separating SHORT rescoring from the first-pass hypothesis. No changes to production or RF operation. The research goal remains incomplete.
