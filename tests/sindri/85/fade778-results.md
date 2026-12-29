# 778 · Buffered recovery adds clean wrong 12800US deliveries

December 28 · Sindri · P0 I25 / I23 · [Frozen scope](https://github.com/Alex-Pennington/mARScom-modem/blob/5a256093a1c4f12af572cbcd457e38c20b8577f0/SINDRI_BACKLOG.md) · [Landed receiver](https://github.com/Alex-Pennington/mARScom-modem/blob/7277795f3b98a300d80f2be224141048cc38aed0/third_party/m110b-appc/src/appc_rx.cpp#L2635-L2654)

**Reject unrestricted activation.** In four paired inside cases with
a data-only mute, direct added two clean wrong payloads and probes
added four relative to off. No clean exact losses here. These are
additional failures to [775](trio775-results.md). Holding the busy
boundary after a failed retry cannot address a clean wrong retry.

| Placement and data | Off exact / wrong | Direct exact / wrong | Probes exact / wrong |
|---|---:|---:|---:|
| Inside, intact (4) | 0 / 0 | 2 / 0 | 4 / 0 |
| Inside, muted (4) | 0 / 0 | 0 / 2 | 0 / 4 |
| Outside, intact (4) | 4 / 0 | 4 / 0 | 4 / 0 |
| Outside, muted (4) | 0 / 4 | 0 / 4 | 0 / 4 |

Uncounted following messages were absent. All delivered followers
ended at the intended 3840-bit boundary with EOM. The wrong
480-byte outputs **matched the corresponding outside stock bytes**
for each seed and sync condition. Recovery exposes an existing
uncoded quality failure in a new location. It does not need to
change a decoded bit to increase wrong deliveries. First reports
including bits and JSON matched across arms on each input.

| Held-out seed | Full sync wrong bits | Partial sync wrong bits | Worst block SNR, full / partial (dB) |
|---|---:|---:|---:|
| 7780201 | 47 | 49 | 42.10 / 28.97 |
| 7780202 | 43 | 51 | 45.30 / 30.22 |

No erasures were reported. All block estimates passed the uncoded
25 dB floor. Full sync (0.999) uses direct in both opt-ins. Blanking
64 symbols (0.806) requires the probe arm inside. Results are paired
across arms with correlated conditions within just two seeds after
discovery on 7780101. These constructed counterexamples establish
reachability only. No streaming, ARM, field incidence, coded-mode
or application claim. No edits to production or the 49 protected
recoveries, which were not rerun.

## Reproduction

From this research checkout, Linux x86_64, Git, Python 3.12, GCC 14.2.

```sh
git fetch origin main
python3 -B tests/sindri/85/fade778.py .
```

The [driver](fade778.py) builds unmodified 7277795 using
[775](trio775.py) and the [777](short777.py) waveform with silent
middle. The truncated first 3200S transmission is followed by a
12800US burst starting at sample 10585 or 39385 at 9600 Hz. Zero
64 samples starting at symbol 208 (zero-based within the first
data frame), leaving preamble and probes untouched. Compare with
the identical burst without the mute. Require 48 observations and
the tables above, SNR within 0.02 dB. Columns give seed, blanked
sync symbols, mute flag, gap samples, policy (0 off, 1 direct,
2 probes), erroneous bits (−1 absent), sync metric and minimum
block SNR. The script checks byte equality before discarding outputs.

Next distinguish sensitivity to abrupt blanking from a smooth
amplitude dip with independent noise, including intact and matched
low-level controls. Count added clean wrongs separately from
shared outside failures and exact additions.
