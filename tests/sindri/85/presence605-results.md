# 605 — genuine probes are not proof of a correct or same-burst mode code

**Decision (2026-12-26): presence is valuable diagnostic evidence but does not validate a mode-override gate.** The false 6000201 noise-tail mode restart has only one supported real code probe. Yet four fresh legitimate-long data/probe sequences with misleading legal first headers yield **zero correct native override recoveries**, and three restart into a THIRD wrong mode despite real pilots. An independent within-probe presence statistic cannot resolve this signed-mode ambiguity. A different actual following transmission also supplies six real-looking code observations after the first has ended. No receiver mode, threshold or acceptance change; advance I11 fault-path test rather than tuning presence or sign cutoffs on these few fixtures.

## Test

Reproduce 6000201 native old short/long by 604 rows and waveform/reference fingerprints. Four new seed clusters: 6050101 true 3200VS AWGN header→3200M; 6050102 true 3200VS Poor header→6400S; 6050103 true 6400S Poor header→3200VS; 6050104 true 6400S AWGN header→6400VL with a real following 3200S. All at channel setting 36 dB. Each short and long matched first has stock truthful header and a physical arm where ONLY the 39 initial-header D-symbols are rendered as a different legal mode; same payload, data, subsequent true probe code, channel/noise seed, lengths and join. No forced mode or decoder secret truth. Initial sync unchanged; the alternate header is deliberately misleading, not an ordinary channel estimate. Eight of eight native vs altered pairs have different rendered hash, identical length/join/reference hashes. Sixteen fresh trace-off/on rows and both old target rows identical in outcomes and waveform/reference hashes. True alternative long cases all carry six genuine code probes physically inside first waveform. No old full panel.

For each native check of six code probes 9–14, compute existing phase-invariant sync-fit per-probe presence (one fitted complex scalar, nominal coordinate ±2 T/2) and a second, same-probe diagnostic. Fit 13 complex taps to the first 20 known symbols (sign absorbed into complex gain), predict held 9 samples after guard in final 11 symbols without refitting at the current native timing. Use existing .40 floor for mean sync template support, and require train and fixed held ≥.40 for each individual local probe. This is read-only support, not sign, timing, or same-burst independence. Frozen contrast: true legitimate native override must still be possible; false absent probes should not qualify. No change to any actual override.

## Outcomes

Matched truthful headers: 8/8 exact firsts (6 clean), 2/2 real following exact clean. Altered legal initial headers: 0/8 exact firsts, 0/2 real following exact clean; zero new wrong-clean or extra-clean reports. These are deliberate waveform header changes, not software candidate-induced regressions. Correct-mode support does not imply delivery; losses were raw/clean misses or unclean outcomes.

| True mode / seed | Native wrong initial header | 14-probe check current/best mismatch, ties | Final mode | Mean sync support | Mean held local | Local supported /6 |
|---|---|---|---|---:|---:|---:|
| 3200VS 6050101 true-long | 3200M | 2/0, 1 | 3200US (restart) | .996 | .995 | 6 |
| 3200VS 6050102 true-long | 6400S | 3/1, 3 | 6400S (no restart) | .078 | .886 | 6 |
| 6400S 6050103 true-long | 3200VS | 3/0, 1 | 4800S (restart) | .693 | .606 | 4 |
| 6400S 6050104 true-long | 6400VL | 3/0, 1 | 6400US (restart) | .996 | .995 | 6 |

All four altered headers initially select the deliberately misleading legal code, consistent with real header waveform. The two AWGN long cases show genuine presence on all code probes above both criteria but native sign training names the wrong mode perfectly. For the Poor long with 3200VS transmitted, broad long-time sync-template coherence is low (.078) even though local train/held supports all six; truthful header same waveform except header fields yields correct clean 7,160-bit first. Thus imposing fixed sync presence ≥.40 could reject genuine fading-mode evidence.

| First/check | Mean sync support | Local held mean | Local supported /6 | Actual mode-check result |
|---|---:|---:|---:|---|
| 6000201 target ordinary (6400S true) | .167 | .184 | 1 | Wrong 3200VS restart; 5 post-burst in noise |
| 6050101 altered short (3200VS true) | .054 | −.587 | 0 | No override; code all after first |
| 6050102 altered short (3200VS true) | .094 | −.087 | 0 | No override; code all after first |
| 6050103 altered short (6400S true) | .186 | −.242 | 1 | No override; 5 post-burst in noise |
| 6050104 altered short (6400S true) | .293 | .993 | 6 | No override, 5 post-first in **real 3200S successor** |

The last short arm shows genuine second-signal presence on the same regularly spaced probe coordinates despite the first having ended; local train/held mean .993, all six pass. Correct first end belongs to first burst, not whichever waveform at later coordinates fits a probe. Additional independent continuity and signed channel phase evidence is needed. 6000201 long same-start replay has genuine code probes (mean sync .700, local .953, 6/6) yet remains truncated wrong clean; absence of probes not its mechanism.

Reject direct use of either presence diagnostic as a mode or EOM admission rule. Zero true native corrective override positives means no meaningful retention estimate for a gate; no tuning, no production changes. The broader sign/endpoint problem remains open. **Next I11** conditional segment-fallback variance fault-path unit test (none observed in prior natural-control traces); then W0 I02/R04 beneficial recovery overwrite controls and history. Retain C85 fifteen tracked research residuals, 49/25/21 primary identities and all integrity checks.

## Reproduce

Linux x86_64 g++ 14.2 C++17 -O3 Python 3.12.16; prepared source from [604](mode604.py). From research branch root:
```sh
python tests/sindri/85/presence605.py --root . --out /tmp/presence605
# optional --prepared /tmp/mode604 --old /tmp/mode604 for pinned recheck
grep -E '^(T604|M604|O604|R605|P604|B604|SCORE)' /tmp/presence605/*-1.trace
```
Join R605 rows by first acquisition, replay, override state and frame index; each O604 covers six preceding R605 entries 9–14 for the same attempt. Columns R605: start, replay, override, code-frame, sync presence, local fit, held prediction, held sample count. Trace positions P604 relative to scorer join T604 distinguish absent code vs next-signal code; never pass join to receiver. All raw traces remain outside Git. No public-clean-clone acceptance or breakthrough issue.
