# 618 — Appendix C marker transparency and explicit DTE framing

**Decision:** the unframed embedded-marker tests are an application-length/transport ambiguity, not evidence that a receiver conforming to the specified first-EOM behavior should continue. An explicit opt-in DTE encoding can eliminate embedded markers in an error-free encoded bitstream and reject truncated/corrupt frames under its checks. It is **not** a native DSP fix or proof of independent transmitter compatibility. Keep C85 open for spontaneous corrupted EOM/quality/physical mode errors and legacy application integration constraints; do not modify the modem or bypass the existing integrity gates.

## Standard and actual implementation

- [ITU-R F.763-5 Annex 6](https://www.itu.int/dms_pubrec/itu-r/rec/f/r-rec-f.763-5-200501-i%21%21pdf-e.pdf), §1.5.2, 1.5.3, 1.5.4.1–2 (printed pp. 50–51): configurable transmit EOM, EOM then zero padding to interleaver block, final mini-probe, receiver scans all decoded bit alignments and terminates at the pattern. A maximum duration in interleaver blocks can be provided through a separate ARQ/control channel; it is not encoded in the waveform and is not necessarily the exact length.
- [MIL-STD-188-110B Appendix C](https://vocal.com/wp-content/uploads/2012/05/milstd_188110b.pdf), C.5.4.3–C.5.4.6 (printed pp. 112–113): same optional TX EOM, first marker termination and externally configured maximum block count; RX still scans even when TX EOM is inhibited. No specified in-waveform independent payload length/escaping/CRC in these clauses. A fixed maximum is not a remedy for a marker within arbitrary payload. Separate higher-layer protocols may constrain or frame data; do not claim all such protocols are ambiguous.
- Actual public source at ab27c572db7708a1dde31a77e7f0f89b7efaa364: `third_party/m110b-appc/src/appc_tx.cpp` appends marker then zero pads; per-block tail-biting/interleaving; no independent length CRC or escaping. `appc_rx.cpp::find_eom` scans every bit (also across a block boundary); selected A/B report truncates at marker, with clean gate based on EOM/re-encode/probe/quality, not payload integrity. `appc_rx.h` documents bytes uninterpreted by modem. A recurring preamble after 72 frames is a mode marker, not a message-length field. At terminal 72-frame boundary the TX removes the final reinserted 72 symbols; this does not solve termination elsewhere, and 615 demonstrated that post-marker data alone cannot establish identity.

Prior 555 already demonstrates identical first-block symbol prefix between a genuinely short and a longer locally generated payload with early marker and matching zeroes. Prior 615/615b demonstrates that later perfect codewords can originate from an unrelated aligned orphan. Repeating either won't establish a unique native discriminator. The operator-level target of arbitrary binary transparency needs a DTE contract; receiver-only suppression of a correctly decoded earlier marker violates ordinary first-EOM semantics. Actual spontaneous false markers and false quality decisions are distinct integrity risks and remain actionable. Do not reclassify the 288 targeted Pi examples as field failures or infer that their application intended lengths are in the waveform.

## Frozen format and reason for marker exclusion

[Plan](framing618-plan.md), [research header](framing618.h), [harness](framing618.cpp). Explicit SDF1 DTE opt-in only; 4 magic +4 length + payload +4 CRC32 ISO-HDLC bytes; serial MSB-first, insert 1 immediately after any 31-bit prefix of 0x4B65A5B2 in the *emitted* stream, pad ones to octet and append four all-one guard bytes. Pack into configured modem bit order. First occurrence cannot arise within emitted stream because the last bit required is 0 and the mandatory 1 breaks every 31-bit prefix (including ones involving stuffed bits). Any occurrence starting in the 31 bits preceding true EOM cannot start on ones; ones cannot complete a marker beginning earlier. Decoder consumes stuffing deterministically, validates magic/length (max 65536)/CRC/exact byte extent and exact canonical re-encoding before releasing payload, only following native clean+EOM. It checks exact bits rather than floored bytes. Full valid unrelated frame can still pass: CRC is not authentication or replay protection. Channel corruption may create an earlier marker, and a rejected message is not a recovered one.

GCC 14.2, Linux x86_64 C++17 -O3, direct build with reviewed public overlay applied only to disposable source. 66,122 deterministic round trips, 132,244 byte-order checks, 66,122 true-EOM boundary checks (all 65,536 two-byte payloads, 256 single bytes, varied lengths to 65536, marker offsets incl non-octet and boundaries, repeated marker/31-prefix, zero/ones, 256 seeded random frames). 64 prefix state-transition checks; independent direct literal reference on selected fixtures; all body-plus-EOM scans find exactly the intended marker. 75,984 truncated bit prefixes and 75,984 individual bit mutations rejected, 330 shifted/extended frames and 90 non-clean/non-EOM controls rejected, no partial payload returned. Different valid frame accepted as intentionally tested. This covers tested corruption and exact encoder construction, not all multi-bit CRC collisions. Framing byte overhead 16–24 in this property set; not a universal maximum. Added wire bits can require a full additional block: near boundary, 3200S 413–428 bytes and 6400S 845–860 bytes incur one additional 2,583-symbol block in sampled cases (1.07625 s). Overhead is not free even if bytes are small.

## Bounded native user-payload results

Six fresh seed clusters 6181101–06, 14 distinct original first payloads, two TX encodings each (28 distinct rendered waveforms; same payload, keyed duration and calibrated shared sync, same-seed channel/noise, not identical waveforms). 6400S 36 dB AWGN/Poor. 4 early-marker longs, 4 ordinary longs, six short including two orphan-only cases. Six real following cases, noise-only tails and unrelated aligned late block without initial sync as separate controls. Actual native buffered probes overlay unchanged. Score user exact only with native quality+EOM and exact start/mode/bytes/bits (and explicit frame verification when enabled). All arms use stable 8 s input duration and first-block count/duration unchanged by 16-byte wire overhead in these fixtures.

| Panel | User first clean exact /14 | First wrong clean | Following clean exact /6 | Extra clean | Report count |
|---|---:|---:|---:|---:|---:|
| Raw data | 6 | 3 | 3 | 0 | 18 |
| Explicit frame | 8 | 0 | 3 | 0 | 18 |

| Paired early marker | Raw returned bits / intended bits, verdict | Framed wire extent / verdict |
|---|---|---|
| 6181101 AWGN successor | 960/7784 clean truncation | 7912/7912, user exact |
| 6181102 AWGN noise tail | 800/7656 clean truncation | 7784/7784, user exact |
| 6181103 Poor successor | 520/7688 rejected | 7816/7816 reported but rejected |
| 6181104 Poor noise tail | 824/7792 clean truncation | 7920/7920 reported but rejected |

Thus two raw intended-length mismatches become exact with changed transmitted format; one becomes a rejection rather than a gain. All six raw exact firsts and all three raw exact following identities retained. No exact loss or wrong/extra accepted in this small paired application test. Two orphan controls: AWGN short exact both, Poor short rejected both; no extra app report. Independent pure-noise controls 6181201/02: 0 native reports, EOM, or application accepts. No native delivery/gate changes. The 3 raw intended-length mismatches are deliberate marker examples; they add to the existing mechanism record (30 tracked research residual observations: 29 wrong-intended-length/other wrong and one veto, plus original seven), not evidence of new decoder regression.

The first native harness emitted a malformed kind field from a printf string type; fixed only that logging argument and re-executed bounded 28-arm test. All 28 input hashes, all non-timing fields except that label, native and application outcomes identical. An initial compile name collision and missing optional timing executable were corrected before testing; no outcomes selected or dropped. A GCC inlining warning from existing `appe::audio_filter` appeared with -Wall; no modification made. Timings not a controlled latency or resource measurement. No independent transmitter, stack interoperability, native ARM, or held-out legacy 49/25/21 re-test. A future framing integration requires both DTEs to choose this contract, bounded transport-size/latency budgets, real application framing, error/delivery invariants, independent clones/endpoints, and explicit separation from bare mode. This is not a DSP candidate to submit to Pi or publish as breakthrough; no production/default/interop change.

## Reproduction

Fresh public checkout at report commit (no private files). GCC 14.2, git, patch; set no `NDEBUG`. Only scratch copy patched. Source is in repository; no raw inputs or traces in Git.

```sh
o=$(mktemp -d)
cp -a third_party/m110b-appc/src "$o/src"
sed -e 's|a/third_party/m110b-appc/src/|a/|' -e 's|b/third_party/m110b-appc/src/|b/|' tests/sindri/85/current.patch | (cd "$o/src" && patch -p1 --batch --fuzz=0)
g++ -std=c++17 -O3 -pthread -I"$o/src" -Ithird_party/m110-modem/src -Itests/sindri/85 "$o/src/"*.cpp tests/sindri/85/framing618.cpp -o "$o/native"
"$o/native" properties
"$o/native" native
"$o/native" extra
```

Require exact property counts and 28 categorical native outcomes above, 2 nulls empty, expected cost examples. Native same-seed identity across platforms still depends on R14 explicit draw order and hashes. Future C85 next meaningful work: separate actual earlier-marker corruption from valid marker semantics (I09), create disjoint marker-free legitimate payloads with channel-induced candidate EOM corruption/false clean evidence and authentic-length controls; no retesting deliberate raw early-marker format as an error-correction problem. Preserve existing 49 identities and all gates. Next priority I13 physical speech timing/envelope; I12 shared 4800S baseline and W0 localized interference remain open.
