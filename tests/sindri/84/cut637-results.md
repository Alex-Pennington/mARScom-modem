# I16 — 637 actual station completion provenance

**December 27, 2026. Completed diagnostic, P0 remains open.** [Frozen plan and
reproduction](cut637-plan.md) (before any result:
[a9cfd6a](https://github.com/Alex-Pennington/mARScom-modem/commit/a9cfd6ab452b093aed74dc9b4622c424ed360839)).
[Driver](cut637.py), [independent record/WAV checker](cut637-analyze.py).
Stock study [observer pin](https://github.com/Alex-Pennington/mARScom-modem/commit/cd6a88d9beb198eaedd1e46adff424537677ac2b);
the only changes from study stock in that pin are RX/host observation.
Linux x86-64, GCC/G++ 14.2.0, Python 3.12.16, NumPy 2.3.5. Local offline
synthetic generation with the pinned TX; local loopback DTE only.

## Measured result

26/26 unique PCM hashes, 26/26 native-to-trace ML non-timing identities,
8/8 full/cut length, source hash, actual byte prefix and zero suffix matches.
Post-run checker reads every WAV and recomputes truth from the frozen seeds
and scores each native/trace payload independently of the saved score.
No altered decoder policies. Two separate seed groups crossed four modes.

| Stimulus | Cases | MF exact complete with true EOM | ML exact complete with true EOM | MF accepted false complete | ML accepted false complete |
|---|---:|---:|---:|---:|---:|
| Intact marked 512 bytes | 8 | 8 | 8 | — | — |
| Genuine marked 256 bytes | 8 | 8 | 8 | — | — |
| 512 byte input cut at nominal half-data | 8 | 0 | 0 | 0 | 6 |
| Silence / Gaussian noise | 2 | 0 deliveries | 0 deliveries | 0 | 0 |

Each of the following cut results occurred on **both independently generated
payloads**. Both cores returned exactly the prefix shown, including zero
overlap bit errors and zero extra bits. The expected message was 512 bytes.

| Mode | Prefix bytes | Missing bits per case | MF status | ML status | Native EOM seq / detected / success |
|---|---:|---:|---|---|---|
| 600S | 225 | 2296 | accepted prefix, not complete | accepted LAST (order 4) | 0 / 0 / 1 |
| 1200S | 180 | 2656 | accepted prefix, not complete | accepted LAST (order 4) | 0 / 0 / 1 |
| 2400S | 180 | 2656 | accepted prefix, not complete | accepted FIRST_AND_LAST (order 2) | 0 / 0 / 1 |
| 1200L | 0 | 4096 | decode failed, not complete | decode failed, no LAST | 0 / 0 / 0 |

Thus the six ML false completions have a total of 15,216 missing bits
(1,902 bytes); all six returned prefixes are accurate. This is **not a
payload substitution or a new regression**; the defect is the distinction
between accepted transport closure and message completion. MF accepts six
prefixes as native success but reports EOM=false; none is complete in the
study score. The study's 110A live completeness is LAST, with acceptance
tested separately. The two 1200L cuts have not completed an interleaver
block and do not falsely complete.

## Actual causal trace

For all six failures native block records have terminal LAST=1 and pass=1,
and native final result has EOM sequence=0, detected=0, success=1. The
station's [rx_block/rx_end/end_reception](https://github.com/Alex-Pennington/mARScom-modem/blob/cd6a88d9beb198eaedd1e46adff424537677ac2b/third_party/m110-modem/m110_lan/main.cpp#L702-L787)
emits LAST in READY, before final private verdict is assigned; the captured
wire trace at LAST has verdict enum 3 (initial decode-failed default).
Native end then calls rx_end(ok=1), with no cut or below-quality state,
which sets private verdict enum 1 ACCEPTED; that verdict is sent at
NO CARRIER with LAST already sent. The observer's actual verdict is matched
to the final data packet ID; it is not inferred from a signal or output
length. All six have this identical sequence. Recording MF checks EOM
instead. The
[actual live frontend](https://github.com/Alex-Pennington/mARScom-modem/blob/cd6a88d9beb198eaedd1e46adff424537677ac2b/tools/live_110a.py#L1088-L1138)
sets 110A complete from last_flag (only 110D additionally checks accepted).
This is sufficient to account for the study's 110A false-complete score
on these clear inputs. No heuristic EOM, quality-cut, forced end, or whole
fallback caused these six. Different from I06 (zero-pattern false native
EOM) and I15 (quality-reject advisory data).

Every intact and genuine marked-short control retained exact bytes, true
native marker, accepted verdict and LAST on both paths; 2/2 nulls had no
delivery. Native and trace each had 0 forced, 0 whole fallback, 0 drops;
clock starvation in 3/26 native and 5/26 trace inputs (max observed wake
21.112/25.945 ms, lag 103.923/118.448 ms). No live capacity, CPU or latency
claim. These are deliberately enriched clean controls, not error rates for
the full original study, not short-equalizer/ARM comparative data, and
not proof of correctness across all interleavers.

The [ARM public report](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/31#issuecomment-8026147889)
reported 140/240 truncated ML false completions and zero MF; the
[x86 reference report](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/31#issuecomment-8045635851)
reported 70/120 in ML under both variants. Original receipt-level inputs
and outputs remain unavailable; local verification supports a mechanism,
not verification of those aggregate counts.

## Decision, limits and next test

Do not make transport LAST depend on true marker, or change native
quality-success semantics blindly: station code explicitly needs to close
legacy no-EOM deliveries, and I06 independently demonstrates marker-free
and clipped prefixes can be bit-identical. Keep valid prefix delivery and
wire closure intact. Next I16 test: inspect and trace a distinct interface
completion/provenance field (actual marker, heuristic, terminal reason,
quality success) from native result across private/DTE/API consumer;
first determine compatibility for legal marker-free delivery and actual
quality rejection. Prospective frozen controls must include genuinely
marked full/short, legal marker-free and clipped shared boundary, no data,
quality-rejected prefix and all applicable existing integrity protections.
A fix must remove false completion **without** suppressing valid bytes,
legacy interoperable LAST or valid genuine message acceptance. Require
fresh independent paired controls and preserve all 49 probe-assisted
recoveries before a candidate or ARM validation. No policy change,
candidate, new issue or submission from this diagnosis.

Move to I17's distinct wrong-content acceptance diagnosis while completion
contract is unresolved; [638 preparation](wrong638-prep.md). No repeats.

To recheck a completed run:
```sh
python3 tests/sindri/84/cut637-analyze.py /path/outside/repo/637-run/records.jsonl
```
Expect coverage 26/26, cut/full 8/8, native/trace 26/26, MF/ML intact
plus true-short 16/16 each, ML cut false-complete 6/8 versus MF 0/8,
zero overlap errors and null deliveries. Timing counts can vary. Raw
WAVs, decoded data, logs and caches outside Git.
