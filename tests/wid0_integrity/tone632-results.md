# 632 — spectral pulse did not yield an independent overwrite positive

**Decision: reject tested two-tone family as positive-control source; W0/I01–03 open, ranking deferred.** [Frozen plan](tone632-plan.md), [driver](tone632.py) published at ecfff5d35f596e407b4f80746aea6629006780d9 before outcomes. Same exact native subtree as 627, factor 2, x86_64 GCC14.2.0/Python3.12, isolated generated waveforms. 12/12 full native/pristine and both inherited/exit trace identities, 35 actual gate observations. Two fresh seed clusters, not twelve independent trials. Physical prefixes/nonpulse bytes and pulse hashes/energy matched by construction; same wanted and noise per group.

| Physical arm | Exact EOM /2 | Recovery calls | Changed winner |
|---|---:|---:|---:|
| Base | 1 | 3 | 0 |
| Cleaner | 2 | 0 | 0 |
| Target pulse | 1 | 3 | 0 |
| Off-time twin | 1 | 4 | 0 |
| Noise only | 0 | 0 | 0 |
| Noise + pulse | 0 | 0 | 0 |

All 5 complete EOM exact (240 bits). Zero wrong EOM and all four nulls no EOM/no observed Walsh block, despite acquisition flags. Seed 6320101 base/target/off-time all acquired but no actual word trace/commit; cleaner exact. Two same-prior/target hash comparisons missing; not failures of the paired-state hypothesis or zero data errors. No weak-disagree attribution without a native block.

Seed 6320102 two target-state comparisons observed and match prior, on-time target hash differs, off-time target hash identical. Stable/target/off-time all exact. At actual block1, q .308414/.258692/.308414, alternate wins, cached lag14, native recovery eligible all three. First→refined→final errors 23→0→0, 20→0→0, 23→0→0. Later off-time block3 adds a 10→0→0 ordinary repair. All 10 native recovery winners unchanged (including repeated pre-target or same target exposures and marker calls). Ordinary refinement is not native overwrite benefit. No paired decoder gains or losses (different physical inputs). Previous 611 selected retained beneficial and 603 harmful overlaps still stand; no fresh independent changed-to-exact positive, no guard or score ranking, no ARM submission. Retain no-word residual in W0/R05 (seed 6320101); do not repeat 607/612/614/616/622/627/632 or search for favorable seeds. Next new evidence is required for ranking; advance P0 I06 600S incomplete-vs-true-EOM physical truncation and zero-tail attribution. Preserve factor 2, 49/25/21 and integrity protections.

Reproduce using [frozen plan](tone632-plan.md), scratch only.
