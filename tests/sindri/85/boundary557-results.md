# Appendix C 557: cross-pass continuation and short suffix diagnosis

**Decision (2026-12-26): reject 557 as a delivery candidate.** Keep the production
defaults and all existing integrity protections. This is a bounded diagnostic,
not a public breakthrough or promotion of 555/556. The short-suffix veto
withheld one of the three 556 residual wrong deliveries, but did not repair it;
the other two and three new Poor fading cases remain wrong. Do not relax
cross-pass evidence or select a B-only payload by truth. The frozen primary
49 probe-assisted identities remain a required regression gate, not an asserted
property of 556/557.

Base: [8318a320](https://github.com/Alex-Pennington/mARScom-modem/commit/8318a320dc88c0de5241d05a5b6da7e02eb12e9a);
[555–556 report](https://github.com/Alex-Pennington/mARScom-modem/blob/1559610826e6b1fcd6e5612c6a291d9d53acdc8b/tests/sindri/85/eom555-results.md).
The local run fetched 20 public source/harness blobs at the pinned revision and
verified the Git blob hashes before building in a scratch snapshot. It did not
use private inputs. Linux x86_64, GCC 14.2.0, Python 3.12.16, C++17 -O3 and the
public synthetic transmitter and channel. This was not a full fresh-clone
integration or independent transmitter/native ARM64 validation.

## Hypothesis and frozen screening

* An exact marker with 16–63 available trailing bits and at least 25% ones in
  both passes (same prefix) is suspicious, even when the previous 64-bit
  dense-suffix heuristic cannot evaluate it. Veto the clean verdict, not the
  bytes. Bounded 556 consensus repair is still permitted.
* When B alone finds a clean later marker, require exact agreement with the
  old prefix including the embedded marker, same start and variant, at most
  one extra block, zero fill to block end, no overlapping following report,
  and no interior detector candidate above the stock floor (0.20). Re-encode
  the last B block against the actual A soft symbols using the same
  deinterleaver. Require >=95% finite nonzero observations, <=6% hard
  disagreement (existing raw quality limit) and <=1% weighted disagreement
  (diagnostic screen, not a validated threshold). Even if all pass, veto only;
  never publish the disagreeing B payload. The two passes share the input and
  are correlated, so this score is not independent proof.
* Freeze before fresh outcomes. No threshold adjustment, payload truth in
  selection, new acquisition, streaming/default changes or new pool task.

## Targeted reproduction: six distinct waveforms

One target and one paired ordinary control per seed, not the full old panel.
All 18 baseline policy rows matched prior 556 baseline non-CPU fields exactly.
Versus archived 556 continuation, 15/18 rows matched every non-CPU field;
the three differing rows are a single waveform under the three policies.

| Prior residual seed | Original marker (bit) | Replay B marker (bit) | A-vs-B coded raw / soft disagreement | 557 |
|---|---:|---:|---:|---|
| 5561001 | 456 | 8816 | 15.267% / 4.812% | Wrong retained |
| 5561102 | 1040 | 7416 | 13.260% / 0.348% | Wrong retained |
| 5561202 | 6864 | none | not applicable | Wrong withheld; no exact rescue |

For the first two, A had no marker in the replay and no detected inner sync
above 0.20 was logged. Neither reached the 6% A-observation hard limit; the
first also failed the soft threshold. Large A/B hard-stream disagreements are
not independent confirmation. For 5561202 both agreed on all 6912 decoded bits
of the first block, including 11 ones in the 16 available suffix bits. Skipping
the marker found no later marker in either pass. First clean changed 1→0
and wrong 1→0; all raw fields, report counts, and following identities
remained unchanged. This is one veto, not recovery of the transmitted message.
Each residual is one waveform, not three.

## Disjoint fresh controls

48 distinct waveforms (24 seed groups), 36 dB prefilter SNR, AWGN and Poor
channels. Each of six shapes/channel uses two seeds: quiet64, boundary,
quietblock twins with 3200S and 6400S followers, boundary twins plus
modulated decoy, and shortfill. The shorter twin ends at the embedded
marker's position; the longer starts with that prefix and the marker/zero-fill
rest of the first block. The independent TX-symbol check verifies all 12
shorter symbol sequences are exact prefixes of the longer sequence. It does
not imply identical noise on different waveform lengths or identical
pulse-shaped samples at the splice. All three policies evaluate each waveform
with no duplicated statistical count. Baseline (no 556), prior 556 and 557
share generator inputs within each waveform.

| Quantity per acquisition policy | Baseline | 556 | 557 |
|---|---:|---:|---:|
| First clean exact | 16/48 | 29/48 | 29/48 |
| First raw exact | 22/48 | 35/48 | 35/48 |
| First clean wrong | 17/48 | 3/48 | 3/48 |
| Following clean exact, stock | 26/40 | 26/40 | 26/40 |
| Following clean exact, direct | 27/40 | 27/40 | 27/40 |
| Following clean exact, probe | 28/40 | 28/40 | 28/40 |
| Additional wrong/extra clean following | 0 | 0 | 0 |

The eight decoy inputs have no valid following payload and are excluded from
the following denominator. Against baseline each policy gains 13 exact firsts,
removes 14 wrong firsts (13 repairs, one veto), loses zero exact/raw-exact, adds
zero wrongs. Against 556 there are **zero** changed non-CPU fields in all 144
paired policy rows, zero gains, losses, wrongs removed or newly wrongs. The
three remaining wrong accepts per policy are the same three waveforms:
5571002 quiet64, 5571201 and 5571202 quietblock longer twins. All show B-only
later marker at the transmitted bit length (not proof of full payload
equality); coded raw/soft disagreements are 20.030%/1.847%,
10.319%/0.301%, 23.589%/1.188%. The later-marker veto fired zero times;
the short veto fired on two fresh boundary waveforms (six policy traces) but
the prior repair already gave the same final outcome. The true-end controls
are useful because the first block's codeword alone cannot distinguish
continuation from end. Do not use zero-rich first-block fill as sufficient
proof.

CPU recorded per waveform includes trace, offline replay and cross-pass
diagnostics, not a controlled deployment benchmark. No peak RSS or on-time
streaming result claimed. This finite panel is not a rare-failure bound.

## Reproduce

From a public checkout of the commit containing this report, with the
8318a32 baseline sources and existing 555/556 harness unchanged:

```sh
python3 -B tests/sindri/85/boundary557.py --root . --out /tmp/appc557-diagnosis --phase diagnosis
python3 -B tests/sindri/85/boundary557.py --root . --out /tmp/appc557-fresh --phase fresh
python3 -B tests/sindri/85/boundary557.py --root . --out /tmp/appc557-fresh --phase summarize
src=third_party/m110b-appc/src
g++ -std=c++17 -O2 -I"$src" tests/sindri/85/twin557.cpp "$src/appc_tx.cpp" "$src/dsp.cpp" "$src/fec.cpp" "$src/tables.cpp" -o /tmp/appc557-twin
/tmp/appc557-twin
```

Use fresh directories for both decode commands. The final executable checks
the 12 twin sequences (expected stdout: `12 exact coded-symbol prefix twins`).
Expected counts above are exact integer targets (not tolerances). Decode
scoring compares exact bit length and bytes, with acquisition policy as a
separate field. The summarize mode compares every non-CPU field and paired
identities with 556 as well as baseline. The AB557 trace includes observed
bit lengths, marker positions, short suffix counts, shared hard-stream
mismatches, A observation disagreement and interior synchronization metric.
No raw audio, payload or private evidence is checked in.

## Next falsifiable alternative

Keep the five B-only wrong cases (two previous, three fresh) and the one
short-suffix withheld case open; don't repeat previous panels. Compare
the physical first-block endpoint hypotheses on disjoint observations:
expected next mode sync/header versus continuation probe/data grid, with
gain/timing fitted only on earlier known symbols. Independently confirm
block extent and candidate metadata, including B-selected block count versus
A's physical timing. The TX-symbol twins are a direct negative control for
any first-codeword-only test. Test genuinely ended then same-rate/mixed-rate
next bursts, decoys, corrupted fill, and shorter/longer twins; no silent
cross-pass threshold relaxation. Require zero wrong accepted firsts and no
raw/exact or following-identity loss, no additional false/extra clean, preserve
all 49 frozen probe-assisted recoveries (21 stock/25 direct), plus independent
transmitter and full relevant regression, interoperability and cost controls
before any release. Return to the held-out WID 0 uncertainty diagnostic at
the next bounded checkpoint to prevent starvation.
