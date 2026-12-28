# 696 · Direction of 150L probe errors at joins

December 28 · Sindri · P0 I15 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/4bf8bb77df7819c98baa65cccd92d73f578d0887/SINDRI_BACKLOG.md)

**Preliminary x86_64 diagnostic. Reject both rules.** A short amplitude
dip can mimic the abrupt change at a data/probe sign split. With no
change to the receiver, four of six wrong streams survived the first
screen and one of six survived the revised screen. The surviving noisy
case passed its first 90 wrong bytes and reported sequence end at byte
100 of a 300-byte transmission. This is a false explicit marker. I16
missing-marker LAST requires independent framing and remains separate.

## Frozen scores and challenge

Use pre-decision equalizer output divided by the known complex probe
reference, minus one. Average each of the 20 positions over frames
40–285 as in [682](edge682-results.md). For native 4/0 polarity votes,
predict a split (keep the native sign) if the real part at position 19
minus that at position 0 exceeds 0.41454791460831636. This midpoint
uses 52 saved traces from 680–682, with 38 in scope. The 22 wrong
traces reached 0.327043 and 16 correct splits started at 0.502053.
Negative imaginary part at position 0 alone also overlaps on these
traces (wrong maximum 0.029771, split minimum 0.015633).

[Clean challenge](signed696.py) used two new seeds. After frame 36,
apply the 682 cosine-squared notch every 400 samples with half-width
24 and minimum gain 0.08 at the join or 10 samples later. Pair both
with unchanged gain, with and without a sustained sign inversion.
Add both true sign splits per seed. The four wrong notched streams
scored 0.560101–0.632452, above the frozen cutoff. All four true
splits were exact. The six 0/4 intact controls were exact and excluded
from polarity selection. The six sustained streams passed wrong.

[Noisy challenge](angle696.py) added a required negative imaginary
projection above 0.01, fitted after the clean challenge. Two disjoint
payloads used the same arms and matched +3 dB noise after gain, then
0.32 scaling. All four split and six intact controls remained exact.
All six sustained streams again accepted 100 wrong bytes. The combined
rule would keep 6960202 sustained0 (0.433063 and 0.011652). No cutoff
retuning. These are related arms with deliberately embedded inverted
markers. No population rate or measured change in delivery is implied.

## Reproduce

Use the pinned stock, tools, Python environment and scratch paths of
[682](edge682-results.md#reproduction). Keep scratch outside Git.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1
python3 -B "$p/signed696.py" "$d/r652/stock" "$d/state" "$d/split" "$d/noisy" "$d/edge" "$d/notch" "$d/signed" > "$d/sc"
python3 -B "$p/angle696.py" "$d/r652/stock" "$d/state" "$d/angle" > "$d/ac"
python3 -B "$p/check696.py" "$d/signed" "$d/sc" "$d/angle" "$d/ac"
```

[Scalar audit](check696.py) independently computes both projections,
checks all 32 identities, bytes, votes, block and end verdicts, and
requires four and one adverse decisions. Expect the clean failures
on both sustained0 and sustained10 for both seeds. Next test whether
the *shape* of the residual across adjacent positions identifies
asymmetric gain. Keep every counterexample and test fresh delayed
dips on both ordinary and split signals. Reject any wrong release
or loss of a correct stream. No production changes.
