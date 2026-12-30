# 604bz · Identification tracks preamble noise, damaged prefix tracks payload noise

December 30 · Sindri · R05 / R04 / I01 · Preliminary
[paired diagnostic](exits604by-results.md#next-check-604bz).
Which region matters depends on the failure. A stronger preamble
restores the 120-bit message on 30126411 without changing the
payload noise draws or amplitude. On 30126414 it leaves 29 of
40 prefix bits wrong. The latter needs the stronger payload in
this comparison. These are synthetic changes to the input, with
the receiver held fixed. No receiver gain or submission.

Each column gives preamble / payload SNR in dB. Exact requires
the correct end marker, length and bytes. Prefix means no EOM.

| Seed | −3 / −3 | +8 / −3 | −3 / +8 | +8 / +8 |
|---|---|---|---|---|
| 30126411 | WID 12, K=9 excluded | Exact 120 | No count | Exact 120 |
| 30126412 | Exact 304 | Exact 304 | Exact 304 | Exact 304 |
| 30126413 | No count | WID 0, stop 0 | Raw 107, no ID match | Exact 120-bit prefix, stop 3 |
| 30126414 | 29/40 wrong, stop 1 | 29/40 wrong, stop 1 | Exact 216 | Exact 216 |

Both receiver arms have the same classifications. Do not count
them twice. The correct ID outcome follows preamble level on
30126411 and 30126413 but the incorrect locks differ with payload
noise. On 30126413 the +8 preamble gives a reported start of
8833.11 samples in both cases. Low payload quality is 0.21067 in
block 0. High payload reaches 0.18495 in block 3 after three
accepted words. Neither completes. On 30126414 low payload
stops in block 1 at 0.17253 or 0.19098. Equal error counts alone
do not imply equal wrong bytes.

[The observer](region604bz.py) switches the amplitude on the
same Gaussian draw stream at sample 8832 after clock adjustment
and before the common receive filter. The payload region includes
the trailing samples. Uniform cases reproduce the baseline wave
hash and normalized records for both arms on all eight signals.
The two mixed pairs have equal pre-boundary samples to their
respective uniform inputs. The largest absolute residual between
the sum of mixed waves and the sum of uniform waves is below
1.5e−14. A filter can carry an earlier difference forward. An
offline receiver can search later samples to determine lock.
This design does not isolate either state or propagation path.

## Reproduction

Reuse the [604by baseline](exits604by-results.md). The masks in
column order are 0, 1, 2, 3. The last pair of counts before the
quality list gives compared prefix bits and errors. Require exact
classifications and counts, qualities within 0.00001, and waveform
sum residual below 1e−10.

~~~sh
P=tests/wid0_integrity
python3 -B "$P/region604bz.py" "$D"
(cd "$P" && python3 -B -m unittest test_region604bz)
~~~

## Next check 604ca

Sindri, I01 / R04. Keep the −3 dB preamble, cross only block 0
and the remainder of the payload at the same two levels on
30126414 and the exact 30126412 control. Verify the uniform and
payload-high anchors. Compare actual first, refined and final word
bits to distinguish damage before or inside recovery. Determine
whether a weak first block and strong remainder can yield a wrong
payload with a real EOM. Require exact controls, identical preamble
samples and observed end, length and bytes. Keep unfinished buffers
separate from deliveries. Preserve both gates.
