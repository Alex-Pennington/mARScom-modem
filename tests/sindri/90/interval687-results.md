# 687 · One interval of reversed signs explains much of the 300S error

December 28 · Sindri · P0 I22 · Preliminary offline diagnosis · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/3aa8f6f77f81e94578c236471e8eaf45ea56753f/SINDRI_STATUS.md)

**Keep the interval hypothesis for independent challenge.** A competing
path beat the transmitted bits inside block 3 on eight of ten phase
changes. After reversing one selected interval of demapper signs in
transmission order, all ten local comparisons favored truth. All ten
intact or dip controls retained positive margins. A valid dip produced
a one-symbol interval. No decoder consumed the modified values.

## Actual stock deliveries

The [observer](interval687.py) reproduced all 12 [663](release663-results.md)
300S records and added two synthetic payloads on the same channel timing.
All 20 matched the pinned verifier and uninstrumented receiver. Both file
and streaming returned 240 bytes and sequence EOM throughout. The paths
differed in numbers of wrong bits. Full length and a real marker are
insufficient evidence of correct payload.

| Group, per path | Intact exact | Dip exact | Step accepted wrong | Ramp accepted wrong | Phase rejects |
|---|---:|---:|---:|---:|---:|
| Retained | 3/3 | 3/3 | 2/3 | 3/3 | 1/6 |
| Fresh | 2/2 | 2/2 | 0/2 | 1/2 | 3/4 |

Versus the corresponding dip, all four fresh phase changes lost accepted
exact delivery on each path, with zero gains. On 6870101 the ramp rejected
a byte-exact file return while streaming rejected 14 wrong bits. The
accepted 6870102 ramp had 13 wrong stream bits and four wrong file bits.
This is a paired input contrast with two fresh seeds, no receiver change.
Keep these true-marker errors separate from I16 and I15 false markers.

## Block 3 at streaming release

The observer maps both repeats of 360 coded values back to their 720
transmission positions. Recombination must reproduce the native decoder
inputs. After decoding, the [checker](check687.py) re-encodes the known
payload and orients each soft value so a positive sign favors truth.
It selects the interval with lowest signed sum, preferring earlier endpoints
on ties and allowing the empty interval. Reverse its signs, sum the two
repeats and limit at ±127. Costs are minimum half metric differences for
a single excursion from truth rejoining within bits 540 through 719.

| Seed and change | Truth interval, end exclusive | Negative inside / all negative | Native | Reversed | Released-bit estimate |
|---|---|---:|---:|---:|---:|
| 7000040 step | 498–641 | 131/146 | −225 | 773 | 739 |
| 7000040 ramp | 528–658 | 116/131 | −30 | 795 | 795 |
| 6630101 step | 498–642 | 122/124 | −154 | 777 | 816 |
| 6630101 ramp | 535–669 | 125/141 | −111 | 766 | 767 |
| 6630102 step | 498–660 | 145/158 | −214 | 696 | 601 |
| 6630102 ramp | 524–659 | 122/139 | 10 | 803 | 780 |
| 6870101 step | 498–647 | 144/154 | −176 | 814 | 595 |
| 6870101 ramp | 520–673 | 144/164 | 101 | 704 | 674 |
| 6870102 step | 498–656 | 146/150 | −194 | 844 | 841 |
| 6870102 ramp | 529–678 | 136/152 | −116 | 836 | 796 |

The last column is exploratory. Reconstruct alignment to the released
bits from observed differences, select the interval there and score
against truth. All ten estimates spanned 106–160 positions. Controls
selected empty intervals except the 6870101 dip at [520,521), which
changed its margin from 1268 to 1270. Direct estimation without truth
or a difference mask still needs an independent test.

Two wrong streams already had positive native margins. Correct boundary
states and block-wide minimization differ from the actual finite traceback.
The result does not prove that an interval is physically unique, that the
decoder can recover, or that it is safe to change delivery. No gain, live
timing, new Pi request or inference across profiles.

## Reproduction

Use the [683 environment and pins](reliability683-results.md#reproduction).
From the research checkout, keep output outside Git.

```sh
python3 -B "$p/interval687.py" . "$job" > "$d/687"
python3 -B "$p/check687.py" "$d/687" "$d/663"
```

The optional final path is the 663 log. The comparison treats the absent
historical over-range field as null. Expect exact counts and costs. The
checker tests both interval selection and path search against exhaustive
enumeration on 60 short vectors. Output gives seed, arm, release pass,
block errors, negatives, interval endpoints, enclosed negatives, native
and reversed cost, estimated endpoints and cost, then streaming and file
tuples of acceptance, bit errors, sequence and bytes.
