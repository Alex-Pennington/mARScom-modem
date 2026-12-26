# 604 — Appendix C mode override consumes post-burst noise

**Decision (2026-12-26): isolate the wrong-mode mechanism on 6000201 ordinary; reject a static long-horizon probe-sign predictor.** The initial native header was correctly 6400S; the native frame-14 check on a burst that has already ended falsely changes it to 3200VS. This is a different mechanism from embedded-EOM truncation on the long twin. The PLL-only ablation avoids the initial restart, but the same false mode override still happens in its diagnostic continuation replay. No policy or integrity change.

## Bounded provenance test

Reproduce 6000201 and 5910301 short/long target twins from [601](dd601-results.md) for masks 0 (native) and 2 (DD PLL only withheld); compare result rows outside CPU and all waveform/reference hashes with 601. Three fresh seeds: 6040101 Poor 36 dB genuine 6400S, 6040102 Poor 36 genuine 3200VS, 6040103 AWGN 36 genuine 3200VS with true 3200S following burst. Generate actual short and longer first transmissions without an embedded marker for each fresh seed; the longer genuine 3200VS uses multiple real blocks to span the full mode code. Decoy families contain a noise-only successor, not a second message. Native trace output captures all initial header D scores, legal header fields, chosen mode, restart decision, pre/post-data phase and frequency, trained +/- probe errors and observed signs. Log mode-independent pilot-7 channel fit, fixed forecast of probe 8, then fit probe 8 and forecast 9–14 without any data decisions/phase refit; require each of the existing .40 support floors and each unique fixed sign. Truth and known transmission endpoint are synthetic scorer annotations only, not used by RX or to choose modes.

8/8 targeted mask cases reproduce prior native/ablation output and matching waveform/reference hashes; 12/12 fresh mask trace-off/on scores and input hashes identical. All 6 fresh firsts clean exact in both masks, two genuine following cases clean exact in each, zero extra clean and wrong clean. All fresh true first modes correctly identified; no candidate acceptance. No full 49 panel rerun.

## Actual mode transition

6000201 ordinary, true first 6400S 1,368 bits, waveform first/successor join sample 13,945 at 9600 Hz, actual first acquisition 2,413. Same for both masks. Initial header selected D0/D1/D2 0/4/4 (mode 6400S), minimum trained runner-up margin 45.7798 for both. Native no override until frame 14. The true mode's probe signs 9–14 are +−−+−−. Native observed ++−+−+ exactly equals the 3200VS code (mismatch 2 to header, 0 to unique best); existing rule restarts 3200VS and returns unclean 8,064 bits without EOM. Wrong mode not attributable to preamble header failure.

| Mode code probe | Start sample relative to true first/successor join | Native observed | True code if probe existed | Fixed 8→probe max score |
|---|---:|---|---|---:|
| 9 | −176 | + | + | .482 |
| 10 | +972 | + | − | −1.579 |
| 11 | +2122 | − | − | −2.731 |
| 12 | +3270 | + | + | −3.239 |
| 13 | +4416 | − | − | −1.572 |
| 14 | +5562 | + | − | −2.120 |

The last five probes were **entirely after the true transmitted burst**, in the deliberately noise-only successor. Only probe 9 has independent fixed support. Mode-independent probe 7 fit .587, 7→8 held .442, 8 fit .513. Native phase before→after data loop for probe 9 −.02→0.00 radians; later noise probes phase evolves to −.59. Relative observed sign is computed by comparing adaptive up/down training errors even when no true probe is present. The false mode code does not demonstrate a genuine mode transition.

Mask 2's initial 6400S path stops with clean exact 1,368-bit first before probe-14 check; its later diagnostic continuation replay spans noise and **also** triggers 3200VS on the same 2/0/unique sign counts, at identical code geometry. Replay does not replace the 6400S first. Thus the earlier 601 gain is not evidence that freezing the PLL makes the mode classifier reliable; it changes stop/extent and prevents the initial path from reaching the false mode check. No confirmation of a corrected phase trajectory alone.

Long 6000201 originally truncates 1,368/8,176 with clean wrong payload; same-start continuation check sees true known six signs and no override, PLL-only path remains 6400S but vetoes clean (not repaired). 5910301 400/8,504 clean wrong first remains under both masks despite correct 6400S header and correct six native signs during replay. These long failures are separate from noise-tail wrong mode.

## Held mode evidence limits

Fresh true-short 6040101 continuation replay also tries frame 14 in noise; only probe 9 is in first burst, no override in either mask. Its true-long twin has 0 sign mismatches across all 6 native genuine probes, but fixed pilot-8 forecast only supports 3/6 under .40; 5910301 long and 6000201 long replay 1/6 or 2/6 respectively. Genuine Poor 3200VS long native signs all correct (0 mismatches), fixed fit 7=.244, 7→8=.234, 8=.167, no supported sign. AWGN true 3200VS long all 6 qualify, 7=.997, 7→8=.996, 8=.996, minimum correct held .982. Static long-horizon phase/timing forecast fails genuine fading cases; do not make it mandatory.

**Next falsifiable test**: test the actually missing observation, not the mode identity. Measure the existing sync-fit phase-invariant presence template per code probe, and a separately trained within-probe held tail; do not use transmitter extent in the decoder. Compare the 6000201 known wrong override and new short/noise twins to fresh long genuine 6400S/3200VS with deliberately misleading legal initial header symbols but unchanged payload and subsequent probe code; genuine native override must remain possible. Require support on real overriding code and no support on absent probes before considering a gate. Keep original protections and 49/25/21 identities. If no independent discriminator, advance conditional I11 variance accounting; 15 residuals still tracked, no new clean wrongs on these controls. No full acceptance or breakthrough.

## Reproduce

Source builds via public [601](dd601.py); Linux x86_64 g++ 14.2 C++17 -O3 Python 3.12.16. Executed copied prepared 601 with new trace, verified target rows/hashes against 601; from repo root:
```sh
python tests/sindri/85/mode604.py --root . --out /tmp/mode604
# optional --old /tmp/dd601 to assert targeted identity; --prepared /tmp/dd601 for source
```
Public synthetic trace program only. No private data, raw recordings, trace records or binary in Git. No production change.
