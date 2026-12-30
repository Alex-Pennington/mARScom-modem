# 604cg · Adjacent-pair averaging fails the paired screen

December 30, 2026 · Sindri · P0 I01 / R03 · preliminary

**Reject this score as a replacement.** It restores one selected
discovery but adds five errors to a different wrong payload. There
were no fresh gains. Neither receiver nor cluster defaults changed.
The [frozen screen](pooling604cf-results.md#next-check-604cg)
requires both fresh evidence and no paired damage.

## Discovery and dynamic expansion

The [temporary patch](dynamic604cg.py) evaluates every overlapping
pair of 20 ms intervals once plus one singleton at each end, halves
the sum, then normalizes per timing and maximizes. This equals
averaging both partitions before timing selection. It changes
initial ordering and therefore the eight expansion parents.

30126424 now delivers exactly 464 bits in each arm, versus the same
endpoint with 16 wrong bits before. Truth moves from 40th to first
initially and from 45th to first after expansion on block 8. Blocks
3 and 4 remain first. Against [604cf](pooling604cf-results.md),
all three normalized scores agree within 1e−12 on all shared words
(4,813, 6,436 and 3,183 respectively for blocks 3, 4 and 8).
The new visited sets have 8,086, 7,252 and 8,095 words respectively.

## Paired outcomes

Each cell applies separately to arm 0 (native compensation) and
arm 1 (flat). Their classifications and bit counts match. They
share a signal. Inputs and payloads were checked for equality across
builds. Only the discovery used the instrumented candidate for grading.

| Signal | Baseline | Mean score |
|---|---|---|
| 30126421 at −3 dB | Exact 296 bits | Exact 296 bits |
| 29126417 at −3 dB | 21 wrong of 208 | 26 wrong of 208 |
| 31126431–34 at −3 dB | 4/4 exact | 4/4 exact |
| 31126431 at +8 dB | Exact 312 bits | Exact 312 bits |
| 31126435 noise | No EOM | No EOM |

The four fresh weak signals contain 312, 176, 248 and 440 bits.
The +8 dB comparison shares its seed with the first. No fresh
baseline miss, paired exact loss or new wrong completion occurred.
The new errors occur inside an already wrong delivery. This small
screen cannot establish a rate, safety or platform parity.

## Why the negative control failed

Both builds release the same correct suffix after block 0 on 29126417.
The [604ae](coverage604ae-results.md) result repeats for the native
score. Both ordered searches visit identical initial multisets. They
share three top-eight words and 3,996 distinct visited words. The
nearest parent worsens from 15 to 19 errors. The nearest reachable
word stays seven bits away. Both winners were already in the initial
list, so expanding different parents cannot explain the switch.
Averaging repairs six bits and damages eleven on this block. No score
on either visited set can recover the transmitted word.

## Reproduce

Use the [604ce environment](interval604ce-results.md#reproduce).
Start from the repository root. All traces stay outside Git.

~~~sh
P=tests/wid0_integrity
D=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1
python3 -B "$P/kit604ab.py" "$D/baseline"
python3 -B "$P/pooling604cf.py" "$D"
python3 -B "$P/dynamic604cg.py" "$D"
(cd "$P" && python3 -B -m unittest test_dynamic604cg test_pooling604cf test_interval604ce)
~~~

Require the table, shared counts and bit changes above. Expect
`screen passed False`. No ARM submission or breakthrough issue.

## Next check 604ch

Sindri, I01 / R03. For each weight from 0 to 1, mix the original
and mean scores before maximizing over timing. Intersect the exact
linear winning intervals for truth on 30126424 block 8 and the old
winner on 29126417 block 0. Compare initial and frozen visited sets.
If the initial intervals are disjoint, no common fixed mixture keeps
both choices even with dynamic expansion. Otherwise test surviving
intervals against controls without using the labels for delivery.
