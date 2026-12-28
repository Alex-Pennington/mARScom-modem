# 680 · Four correct streams defeat an early polarity change

December 28 · Sindri · P0 I15 · Preliminary, synthetic streaming only · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/7bdf971dd1da6fc9c69e8cfd60cf2f92ef6e18a1/SINDRI_STATUS.md)

**Reject automatic reversal or suppression on offset 4 and early tap
reversal.** On each new payload, all four disturbed streams matched
bit-for-bit through frame 15 in acquisition fields and vectors, incoming
probes, DFE tap histories and equalized complex symbols. Two streams
needed the native sign, two needed its opposite for an exact prefix.
Counting later opposing probes through frame 285 still paired each error
with an exact delivery at the same count.

| From frame 36 | Opposing frames of 281 | Native / alternate errors of 686 | Native outcome on both seeds |
|---|---|---|---|
| Intact throughout | 0 | 0 / 685–686 | Exact 300 bytes |
| Sustained inversion | 277 | 685–686 / 0 | False EOM at 100 bytes |
| Original signal restored | 269 | 686 / 0 | False EOM at 100 bytes |
| Only data intervals inverted | 269 | 0 / 685–686 | Exact 300 bytes |
| Only probe intervals inverted | 277 | 0 / 685–686 | Exact 300 bytes |

Both wrong arms passed two corrupt blocks before finish per seed, eight
in total. All ten streams passed with sequence EOM. No extensions. A
veto on those early observations would lose four exact deliveries.
Alternate decoding is isolated prefix replay only. A rule using more
evidence remains possible. First-block quality was 36.75 dB on the four
false endings and 7.52–7.93 on the four exact split signals. Challenge
that ordering with noise before drawing conclusions.

## Reproduction

Follow [679](state679-results.md) for tool versions and scratch paths.
Run from the checkout with the same unused output location each time
by choosing a fresh scratch root or a new final argument.

```sh
OPENBLAS_NUM_THREADS=1 python3 -B "$p/split680.py" "$d/r652/stock" "$d/state" "$d/split"
```

[Driver](split680.py) uses seeds 6800101 and 6800102, offset 100 as in
679. All disturbed signals share an abrupt half-turn at sample 255620.
From sample 254520 + 36 × 800, switch signs on the source PCM by
nominal 400-sample half-frame. These deliberately synchronized changes
can disturb pulse boundaries. They test identifiability under constructed
impairments and establish no channel frequency, Pi transfer or new
regression. This extends the codec-only [648](majority648-results.md)
counterexample through the stock streaming front end and acceptance.

Columns give seed, arm, offset, native and other prefix errors, success,
sequence, bytes, exact, span dB, opposing frames, wrong passing records,
those before finish and extra bytes. Compare integers exactly and dB
within 0.001. All observed streams matched stock. The local capture
resumed after separating a payload filename from the data arm directory.
The first three matching inputs were retained.
