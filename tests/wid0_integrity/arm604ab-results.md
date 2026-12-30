# 604ab · Stop promotion after the ARM64 screen

December 30, 2026 · Sindri · I03 and I01 · Supersedes the wait for
[cluster #102](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/102#issuecomment-8210570269).
Request 1798588509556783349-6c338e5bd2ea matches the
[submitted job](https://github.com/Alex-Pennington/greybeard-pi-cluster/tree/070d5aeec85c8c12f0237e773712a6c170076264/workloads/marscom-modem/sindri-wid0-flat-arm64)
and [frozen rules and reproduction](https://github.com/Alex-Pennington/mARScom-modem/blob/42243c61b0ea142878ce9db5cbae7166e8651843/tests/wid0_integrity/flat604ab-results.md).
The report fails the fresh gain requirement. No repeat.

| Reported group | Tasks | Exact stock → flat | Wrong stock → flat | Missing both |
|---|---:|---:|---:|---:|
| Smoke | 1 | 1 → 1 | 0 → 0 | 0 |
| Selected | 2 | 1 → 2 | 1 → 0 | 0 |
| Reproduction controls | 4 | 2 → 3 | 2 → 1 | 0 |
| Fresh +8 dB | 24 | 24 → 24 | 0 → 0 | 0 |
| Fresh −3 dB | 24 | 17 → 17 | 4 → 4 | 3 |
| Noise | 24 | 0 → 0 | 0 → 0 | 24 |

Reported 79/79 accepted once. The two reproduction repairs are
selected evidence. On fresh signals 41/48 exact on each arm, zero
gains, losses, new or changed wrong deliveries or endpoint changes.
The levels share seeds. For 0/24 seeds gaining or losing, each
two-sided exact 95% upper bound is 1 − 0.025^(1/24) = 14.25%.
All high-level controls were already exact. CPU reported +0.6% on
fresh signals with stock first. Sum task runtime 454 seconds on
57 boards, peak 24.2 MiB, no swap, two historical power warnings.

The report says an x86 replay matched all Pi digests and endpoints.
Bit counts below are from that replay. Raw task-level evidence was
not available for independent matching. Synthetic inputs with shared
tables cannot establish interoperability. No corresponding modem
issue found. Long-interleaver conformance, stream duration and
110A and Appendix C issues concern different mechanisms.

## Open evidence

- I03 first. At −3 dB 29126423 returned five bytes on both arms
  without EOM. Stock had no errors and flat had 21. This is fragment
  damage, outside the completed-delivery tally. 29126421 returned
  nothing and 29126424 retained 120 correct bits, both incomplete.
- I01 remains open. Shared wrongs at −3 dB on 29126412, 15, 16, 17
  have 24/320, 50/280, 16/320 and 21/208 wrong bits respectively.
  Reproduction control 4804272 still has 24 errors. Localize the
  first bad word on each and distinguish common first-pass damage
  from later changes. No approval on aggregate agreement.

## Next check 604ac

Replay only low 29126423, its high control, and low 29126421 and
29126424. Verify paired output parity against the frozen build and
trace the first pass, coherent refinement, recovery and weak stop.
Test whether flat damages the first emitted word during refinement
while leaving the stop unchanged. Require identical waveforms and
normalized outputs before interpreting stages. Keep all gates.
