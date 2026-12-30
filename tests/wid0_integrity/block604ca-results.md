# 604ca · A stronger remainder carries a damaged word through the correct end

December 30 · Sindri · P0 I01 / R04 · Preliminary
[paired mechanism check](region604bz-results.md#next-check-604ca).
On 30126414 both arms return a 216-bit payload at the expected
EOM with 29 wrong bits when only the remainder after the first
word is stronger. Every wrong bit is in the first 40 bits.
With weak noise conditions throughout, those same bits appear
in an unfinished buffer. This is an input contrast on the same
baseline receiver. No decoder change or population estimate.

| Block 0 / rest (dB) | First / refined / final errors in block 0 | Released blocks | EOM bit | Errors / compared bits |
|---|---|---:|---|---|
| −3 / −3 | 19 / 29 / 29 | 1 | absent | 29 / 40 |
| +8 / −3 | 0 / 0 / 0 | 2 | absent | 13 / 80 |
| −3 / +8 | 19 / 29 / 29 | 7 | 216 | 29 / 216 |
| +8 / +8 | 0 / 0 / 0 | 7 | 216 | 0 / 216 |

The [observer](block604ca.py) checks the final word against
the actual returned bytes. With a fixed block 0 noise level,
changing the remainder changes zero bits at all three block 0
stages in either arm. The first pass already has damage.
Refinement increases its count by ten. Equal counts alone cannot
show which bits changed. The matched 30126412 control stays
exact at 304 bits in all four conditions on both arms.

The preamble stays at −3 dB. Change noise amplitude before the
common filter at nominal samples 8,832 and 13,952 after clock
adjustment. All preamble samples match. With block 0 level fixed,
samples through the last index before the second boundary match.
The summed waveform residual is under 1.5e−14. Both uniform-low
and payload-high anchors match the [baseline and 604bz](region604bz-results.md)
hashes and normalized records. The mixed inputs need a second
implementation check. Do not weaken EOM, quality or header gates.

## Reproduction

Use external scratch with the 604by baseline and 604bz probe.
Masks 0 through 3 follow table order. Require exact discrete fields
and residual below 1e−10. Unfinished prefixes count separately.

~~~sh
P=tests/wid0_integrity
python3 -B "$P/block604ca.py" "$D"
(cd "$P" && python3 -B -m unittest test_block604ca)
~~~

## Next check 604cb

Sindri, P0 I01. Independently implement the step in additive noise
after block 0 without receiver instrumentation. Require full waveform,
normalized output and bit identity with 604ca at −3 / +8 on
30126414 and exact control 30126412. On disjoint seeds 30126421
through 30126424 use 30126414's channel settings. Compare uniform
−3 to −3 / +8 and the payload-high anchor with weak preamble.
Keep failures and missing IDs in the denominator. Test whether
any unfinished wrong prefix survives bit-for-bit into a delivery
at true EOM. Require the same block 0 samples and correct length.
Any such case extends mechanism coverage, never a performance gain.
