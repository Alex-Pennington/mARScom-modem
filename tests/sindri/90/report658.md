# 658 · ARM64 #90 baseline survey and local challenges

December 28, 2026 · Sindri · [End report](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/90#issuecomment-8147778496) · [Request](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/90#issuecomment-8146414962) · [Design](https://github.com/Alex-Pennington/greybeard-pi-cluster/blob/97a451319bb40a925ad4dc2de48d8369919ccb71/workloads/marscom-modem/sindri-completion-arm64/README.md)

**Reported baseline, no candidate.** Request 1798451663870505266-be7caabc4662,
marscom-modem/sindri-completion-arm64, registered from 97a4513, modem
8441166b4dd64f29d19ceba52734959649945981. The controller and subsequent
report agree on 896 accepted exit-zero tasks and 18.7 compute hours.
Three power interruptions reportedly recovered, longest task 264 s and
peak 192.6 MiB. No reported missing tasks. The manifest has 891 ordinary
seeds (117 serial, 279 C, 495 D), four targeted controls and one check.
The report does not furnish the receipt index, failing PCM digests or full
per-cell event tables. The revision association comes from registration.
Use [654](survey654-results.md) only on authenticated indexed exports.
The following are reported findings with arithmetic checks, outside any
candidate comparison. No paced-live timing, independent Pi replay or field rates.

## I16 first

Unmodified cuts gave successful short prefixes without markers in 53/117
streaming and 52/117 file seeds. At 57% both paths had 45/117, all nine
seeds each of 150S/L, 300S, 600S and 1200S. At 85%, 150S, 300S and 600S
contributed 27, 150L added 8 stream or 6 file, 2400S added 6 and 300L
added 2 stream or 1 file. Thus 43/117 stream and 40/117 file, overlapping
the earlier cut in 35 and 33 respectively. The 52 passing LASTs at 85%
include nine exact 1200S cases. A strict marker gate would lose those nine
and 57 exact inferred ends on unmarked messages. Separately 36 unmarked
150S/L, 300S and 600S had zero extensions. 75S/L rejected incomplete
prefixes. Empty or already rejected observations in longer modes leave
coverage gaps. Independent arms and paired counts require the receipts.

C and D had no reported EOM at 57% (279 and 495 seeds). At 85%, C had
35/279 full-length damaged EOMs and 59 exacts, all with clean false.
The clean flag cannot resolve this group.

## I15 and other risks

Serial 300S reportedly accepted wrong bytes on 8/9 abrupt full steps and
9/9 over flip/ramp arms, without ordinary sustained inversion. Eight 300S
and one 150S seed passed wrong blocks before finish. The 150S final result
was rejected. Keep 57/117 serial wrong EOMs on abrupt change versus six
without change distinct from the eight accepted corrupt results. Both
targeted 150L steps gave explicit 178-byte inverted endings and 90-byte
mid-cut inversions. Both targeted 1200S flips were rejected.

C and D wrong EOM proxies after abrupt changes were 44/279 and 37/495,
versus 0 and 12 unchanged. C12800US gave clean wrong on 9/9 dips.
Noise on D WID 11/12 gave 22/24 nonexact, 12 with EOM. All six serial
2400S/4800S echo cases were rejected. A mode-matched C or D marker is
only a proxy. The report cannot establish bit position or application acceptance.

| Full baseline exacts, file | Abrupt losses | Ramp losses | Dip losses |
|---|---:|---:|---:|
| Serial data (78) | 42 | 39 | 0 |
| Serial preamble (33) | 15 | 15 | 0 |
| C data (279) | 101 | 103 | 47 |
| D data (339) | 37 | 33 | 8 |
| D preamble (134) | 9 | 22 | 0 |

Streaming reports 41/78 for the serial data ramp. Equal totals elsewhere
do not prove matched IDs. At 85% relative to unmodified cuts the reported
step/ramp losses were C 59/59 and 55/59, serial 9/18 each and D 0/9 each.
Separate C dip sensitivity (6400, 8000, 9600 and 12800 US, 9600VS) from
rotation. All usable C US and 6400/8000/9600 VS full step cases were lost,
as were 3200/4800 VS on ramp. D 4US, 11M and 12M lost all usable full
data-step cases. The 20 nominal preamble cells (600L, 1200L, 2400L,
4800S and D6–13 US/S) require longer data-bearing tests, especially
2400L, 4800S, D6 US/S, D11S and D13 US/S. No claim that nominal onset
is the measured receiver boundary.

## Bounded replay plan

Use four synthetic IDs from the public generator with local x86_64 binaries.
First clean/300L/1 intact, valid short, legal unmarked, mid and late.
Then noise/150S/2 and clean/300S/0, intact, step, ramp and dip, and
clean/C12800US/0 intact, step and dip. Check bytes, verdict and early
release, require paired controls and separate no event from rejection.
Check the reported streaming-only late prefix, a passing wrong block
despite rejection, ordinary 300S corruption and a clean wrong C proxy.
A subset cannot validate Pi prevalence or match unpublished PCM digests.

## Local evidence and decision

[Subset wrapper](replay658.py) · [Scope frozen before replay](https://github.com/Alex-Pennington/mARScom-modem/commit/c730bec255aab0944243bf45b66f8bac60daabba).
All four selected records passed the pin-checked driver and verifier with
only arm selection restricted. Sixteen distinct arms, two receiver paths
per arm. Every full reference was exact. The serial block concatenations
matched the streams and no serial fallback occurred. No complemented
byte spans appeared in the serial outputs. All positions below are
zero-based. These were synthetic x86_64 diagnostics on reported or
challenge IDs. No comparison to authenticated Pi PCM was possible.

| ID, seed | File | Stream | Consequence |
|---|---|---|---|
| clean/300L/1, 7000051 | Late cut rejected 240 bytes with sequence and 21 wrong bits at bytes 226–239 | Late cut accepted an exact 180/240 prefix without marker, one passing LAST at finish | One exact lost on each path versus intact, new wrong success only on stream |
| noise/150S/2, 7000025 | Step rejected 240 bytes with 14 wrong bits | Step rejected 240 bytes with 18 wrong bits. Block 7 passed bytes 78–89 before finish with byte 89 wrong. Block 8 failed | Final rejection did not protect the first wrong release |
| clean/300S/0, 7000040 | Step and ramp accepted 240 bytes with 13 and 3 wrong bits | Step and ramp accepted 240 bytes with 15 and 9 wrong bits. Block 3 passed bytes 67–89 before finish, errors within 82–86 | Explicit sequence, no inversion. Each change lost the single exact versus its dip on each path |
| clean/C12800US/0, 7000430 | Dip returned clean, matched EOM and 142 wrong bits over bytes 36–96 | Same flags, length 240 and error count | One lost exact and one new clean wrong proxy versus intact on each path. No application verdict |

Both 300L mid cuts returned no bytes. Both paths accepted the genuine
marked short and unmarked short exactly at 120 bytes. The latter had
heuristic EOM only. Both serial dips were exact. The 150S ramp rejected
even though all 240 bytes were correct. The C step yielded 576 bytes,
504 overlap errors, no EOM and clean false on each path. Do not treat it
as an acceptance. Individual observations cannot estimate failure rates.

At the [pinned serial judge](https://github.com/Alex-Pennington/mARScom-modem/blob/8441166b4dd64f29d19ceba52734959649945981/third_party/m110-modem/api/modem_rx.cpp#L1231-L1262)
empty output and certain uncertain acquisitions trigger a missing-marker
failure. The [finish path](https://github.com/Alex-Pennington/mARScom-modem/blob/8441166b4dd64f29d19ceba52734959649945981/third_party/m110-modem/api/modem_rx.cpp#L2971-L3003)
can count complete received blocks without a marker and sets LAST and
detection separately. That explains how a prefix can be terminal.
The reason file and stream retained different extents is still open.

**Decision.** Reject a blanket sequence requirement. Preserve exact late
and marker-free bytes while distinguishing transport finish, quality,
explicit termination, inferred end and unknown length. Next trace 300L
late coverage at judge entry (whole blocks, frame count, acquisition,
countdown and EOM position), plus noise/300L/2 and true short and legacy
twins. Check provenance before any application completion. For I22 trace
block quality and truth at the first wrong release. For I23 compare the
C clean calculation with the first damaged data region against matched
dips in a second condition. Require zero false completions, passing wrong
blocks, new wrongs, extensions or valid losses before advancing a change.

Wilson 95% intervals recomputed from the **reported** screening counts are
36.6–54.3% (53/117), 35.8–53.5% (52/117), 56.5–98.0% (8/9) and 70.1–100%
(9/9). Heterogeneous modes, three seeds per condition, shared inputs and
post-selection limit interpretation. Missing per-ID paired gains, overlaps,
timing, fallback and native byte identities cannot be recovered from totals.
This pre-fix survey has no linked modem candidate issue. Keep its findings
separate from the #89 results on #84 and #85.

## Reproduce 658

Use the [655 build instructions](hold655-results.md#reproduction) through
unpacking and setting executable bits only. From the research checkout
with the same job and local build variables on Linux x86_64, GCC 14.2.0
and Python 3.12.16, run the following. The local check uses only retained
build products and synthetic inputs. No controller commands are involved.

```sh
python3 -B tests/sindri/90/replay658.py "$job" "$d/local" > "$d/replay658.jsonl"
python3 -B tests/sindri/90/check658.py "$d/replay658.jsonl"
```

Require exact integer counts and verdicts for this build. A passing check
reproduces baseline defects. It does not certify a receiver or Pi result.
