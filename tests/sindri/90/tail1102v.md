# 1102v · Later noise can hide a wrong whole approval

Sindri · December 31 · I07 / I28 · [frozen comparison](https://github.com/Alex-Pennington/mARScom-modem/commit/4dbdfa1ab3a6be63faa110aab97f11aaea23d379) · [#99](https://github.com/Alex-Pennington/mARScom-modem/issues/99) · [#100](https://github.com/Alex-Pennington/mARScom-modem/issues/100)

## Decision

**Preliminary integrity finding.** Both [selected wrong prefixes](twins1102u.md#decision)
became full 360-byte false approvals after reducing noise only
in later blocks. Their correct twins also became full approvals.
Both parsers agreed. Neither the single-error nor 16-pair veto
blocked either wrong claim. The current combined check fails
the zero-false-credit requirement on these constructed inputs.
Do not promote it as general protection.

The checker, code and supplied errors were fixed. The noise
changed. No claim of a software regression, spontaneous decoder
failure, wrong EOM delivery, measured recovery or sensitivity gain.
No receiver change, ARM candidate or breakthrough.

| Selected seed | Zero-based block and bits | Wrong credit before → after | Formerly unsupported block | Single score | Pair score |
|---|---|---:|---:|---:|---:|
| 11034012 | 0, bits 0 and 3 | 89 → 360 | 1 | −8.715 | −53.951 |
| 11035002 | 1, bits 342 and 345 | 269 → 360 | 3 | 4.528 | −5.845 |

The two altered bytes in the second case are 132 and 133.
The first case changes byte 0. On both inputs the affected block
had one far data symbol against a required two, zero far probes
and power above 0.99 both before and after. No remaining block
lacked power after the change. The final-bit check passed. Both
error pairs fall outside the 16 tested pairs. The scores above
are maxima over the alternatives actually tested. All are below
the existing veto threshold of about 20.96. The passed earlier
checks make this different from the [Pi conditional test](probe1102t.md#evidence-from-arm64),
which imposed prior approval.

## Matched controls

The two selected examples were chosen for partial errors, so
their rate cannot be extrapolated. On 11036000–03 and held-out
11036010–13 the same alterations got **zero** wrong credit.
All 32 altered comparisons below were rejected in the affected
block, with adequate overall fit but too many far data symbols.
Both designs share payload and noise per seed.

| Four seeds per group | Flat true | Reduced noise true | Flat wrong approved | Reduced noise wrong approved |
|---|---:|---:|---:|---:|
| Initial | 4/4 | 8/8 | 0/8 | 0/8 |
| Held out | 4/4 | 8/8 | 0/8 | 0/8 |

Use one flat truth per seed, two flat altered claims and two
modified signals per seed, each with its own correct and altered
claim. There were eight independent fresh seeds, with no exact
loss or wrong partial. Zero affected seeds among eight still
allows a two-sided exact 95% upper bound of 36.9% on the chance
of at least one failure per seed under a common rate. Exclude
the two selected cases from this calculation.

Park these individual examples after cycle two. The failure
mechanism stays open. The whole approvals meet the condition
for testing wider pair coverage on independent signals. Require
a measured reduction of wrong approvals on new inputs before
returning to these examples. Preserve every correct whole and
supported prefix and reject any new wrong or false partial.

## Reproduction

Use the same fixed timing, no EOM, supplied 360-byte claims, 1200S
encoder and [pinned checker](https://github.com/Alex-Pennington/mARScom-modem/commit/72a898d52a8a1a57498c37c11ad4fbe145e53480)
as [1102u](twins1102u.md#method-and-reproduction). Begin with
its 8 dB flat input. Keep every sample through the block containing
the error byte identical. Starting at the next block, ramp the
noise multiplier linearly from 1 to 0.5 over 40 symbols, then
hold it at 0.5. This is a counterfactual input change applied
after filtering. Equalization may depend on later samples.
The two affected power estimates shifted by less than 0.000002.
Do not infer that all intermediate features stayed identical.

Continue from the 1102u commands in a separate directory.
Use Linux x86_64, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0 and
GCC 14.2. [Comparison](tail1102v.py) · [tests](test_tail1102v.py)

~~~sh
v=$(mktemp -d)
for g in 0 1 2
do
  python3 -B "$p/tail1102v.py" "$d" "$d/control" "$out" "$v" "$g"
done
python3 -B "$p/tail1102v.py" "$d" "$d/control" "$out" "$v" 2 --verify
(cd "$p" && python3 -B -m unittest test_tail1102v test_twins1102u test_probe1102t test_support1102s test_qpsk1102r)
~~~

Expect 26 new records. Verification regenerates the input hashes
and checks every saved decision without rerunning the receiver.
The selected flat controls were reused. New selected claims cost
0.284 s. Fresh flat claims took 1.750 s for 24 calls and modified
claims took 2.493 s for 32. Peak RSS 129,412 KiB in the measurement
runs. Same CPU exclusions as 1102u. Timing is descriptive.
No private data required for the generators. Only the sparse,
blob-matched checkout was exercised here.
