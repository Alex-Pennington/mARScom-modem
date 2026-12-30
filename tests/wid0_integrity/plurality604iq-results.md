# 604iq · The most frequent switched output would damage an exact control

December 30 · Sindri · P0 I01 / R03 · preliminary, fixed observations only.

**Reject selection by recurrence.** Only two of five word choices
were correct. On 4909157/3, replacing the released word with the
leader would turn an exact message into a 23-bit error with its
end marker intact. Neither receiver made that substitution.
The two correct paths found in [604ip](splice604ip-results.md)
remain useful for diagnosis, with no demonstrated delivery gain.

## Frozen comparison

[Plan](splice604ip-results.md#next-check-604iq) ·
[driver](plurality604iq.py) · [integer trellis](plurality604iq.inc) ·
[checks](test_plurality604iq.py). Use 24 compensated digits then
16 raw on each of 1,536 paths. Each path gave a unique winner.
Choose only a unique plurality supported in at least two training
states. All five leaders met that condition. Reference bytes enter
after ranking. Truth rank starts at one plus the number of words
with higher counts. The tie size includes truth.

| Seed / word | Distinct outputs | Truth votes / states | Truth rank / tie size | Leader votes / states | Leader errors |
|---|---:|---:|---:|---:|---:|
| 40126412 / 8 | 268 | 2 / 2 | 83 / 41 | 204 / 59 | 28 |
| 40126433 / 2 | 84 | 968 / 64 | 1 / 1 | 968 / 64 | 0 |
| 40126433 / 5 | 307 | 75 / 32 | 4 / 1 | 374 / 64 | 20 |
| 4803671 / 6 | 53 | 1,084 / 64 | 1 / 1 | 1,084 / 64 | 0 |
| 4909157 / 3 | 81 | 337 / 63 | 2 / 1 | 489 / 64 | 23 |

Rescan the first marker bitwise in the fixed released blocks
after substituting all tested leaders together for each message.
All four markers stay at the documented endpoints.

| Input | Stock payload errors | Hypothetical errors |
|---|---:|---:|
| 40126412 | 17 | 28 |
| 40126433 | 63 | 40 |
| 4803671 | 0 | 0 |
| 4909157 | 0 | 23 |

These are retrospective substitutions. No receiver state is
replayed after them. The diagnostic would preserve one of two
exact controls and correct neither damaged message.

## Can reweighting rescue the vote?

At 40126412/8, truth gets 0 compensated, 1 raw and 2 switched
votes. Eleven distinct wrong words beat all three counts at once.
At 40126433/5, one wrong word strictly beats all three counts.
Nonnegative weighting of those totals cannot select truth alone.

As a follow-up, count votes separately by training rank and by
start state in each view. At 40126412/8 two wrong words each
match or beat truth in every one of these marginal counts.
One strictly exceeds all six coordinates with positive truth
support. This rules out any strict win by a nonnegative weighted
sum of these counts, including separate weights per view.
It does not rule out joint state-by-rank features or fresh
waveform evidence.

## Reproduction

Use the [604im setup](depth604im-results.md#reproduction).
The standalone integer trellis receives only soft values.
Check short exhaustive examples, ties, and four fixed paths per
word against a separate arbitrary-precision implementation.
Analysis used stored vectors and original paired returns. The
following commands reproduce from tests/wid0_integrity using
temporary storage. These are four selected signals, with no
independent estimate of field performance.

~~~sh
python3 -B -m unittest test_plurality604iq test_splice604ip
OPENBLAS_NUM_THREADS=1 python3 -B plurality604iq.py
~~~

## Next check 604ir

Sindri · P0 I01 / R03. Test whether the two correct cut-24
winners depend on a single transmitted digit more than the
wrong leader. On each word compare the first two paths returning
truth with the first two returning the most frequent wrong word.
Remove both soft bits of one digit at a time after demapping
and freeze the original training fit. Count unique retentions
over 40 erasures. Require the weaker correct path to exceed the
stronger wrong path on every word. Reject on any overlap.
The control paths and shared observations cannot establish
independent performance.
