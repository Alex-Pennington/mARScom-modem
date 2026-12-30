# 604fm · Zero clock deviation trades one exact payload for another

December 30, 2026 · Sindri · P0 I01 / R03 / R05 · Preliminary local rejection

[Predeclared screen](lock604fl-results.md#next-check-604fm) ·
[Probe and cases](anchor604fm.py) · [Scoring tests](test_anchor604fm.py)

**Reject both alternatives.** Setting the post-acquisition rate to
unity repairs 4805682 but corrupts 26 bits of previously exact
4805360. The receiver still accepts EOM at bit 424. Halving the
deviation changes the wrong payload on 4805682 without delivering it
correctly. Neither qualifies for ARM validation. Leave the decoder
and its release protections unchanged.

| Arm | Exact / 11 | Wrong EOM | Incomplete | Exact gains / losses | Newly wrong | Wrong bytes changed on continuing wrongs |
|---|---:|---:|---:|---:|---:|---:|
| Stock | 6 | 5 | 0 | — | — | — |
| Half | 6 | 4 | 1 | 0 / 0 | 0 | 1 |
| Zero | 6 | 4 | 1 | 1 / 1 | 1 | 0 |

The new wrong and loss in the zero arm are the same pair. Nominal
exact rate stays at 6/11 in all arms. Counting only totals would
hide the regression. No arm completed on either noise input.

## Matched outcomes

Values are bit errors on full deliveries at the expected EOM.
A stop is incomplete regardless of the bytes retained.

| Seed | Panel | Fitted ppm | Expected bits | Stock | Half | Zero |
|---|---|---:|---:|---:|---:|---:|
| 4805682 | Known | −154.3878 | 296 | 24 | 17 | 0 |
| 4902120 | Known | 20.7985 | 352 | 0 | 0 | 0 |
| 4805188 | Known | −28.3870 | 464 | 17 | 17 | 17 |
| 4805350 | Known | 0 | 456 | 0 | 0 | 0 |
| 4905515 | Known | −9.6616 | 432 | 31 | 31 | 31 |
| 4906171 | Known | 41.3314 | 432 | 0 | 0 | 0 |
| 4805360 | Known | 68.6137 | 424 | 0 | 0 | 26 |
| 4801671 | Disjoint | 101.5523 | 360 | 8 | stop at 240 | stop at 240 |
| 4805514 | Disjoint | 10.3899 | 256 | 0 | 0 | 0 |
| 4907314 | Disjoint | 0 | 392 | 41 | 41 | 41 |
| 4909892 | Disjoint | 20.4019 | 200 | 0 | 0 | 0 |

On the four disjoint inputs both alternatives retain the two exact
messages and one wrong message unchanged. The other wrong turns
into a stop. The retained fragment needs a separate prefix check.
The paired fragment comparison requires two incomplete arms.
No credit for a suppressed delivery. The two nulls retain no bytes.

## Method and limits

Use the [same generator](paired604ab.cpp) once per input and three
fresh receivers on the same memory buffer. Hold the payload origin
fixed within 1e−9 sample. Apply each factor to measured rate minus
unity only after a valid WID 0 SHORT lock. Preserve the carrier,
selection and recovery code. The archived input parameters, reference
and original receiver outcomes matched all 11 signals. The selection
audit checked 20,720 unique primary IDs and excluded 299 distinct
seed numbers found in prior study code and notes. Per draw order and
baseline class take the lowest SHA-256 of the ASCII string
`604fm-<seed>` among eligible −5 dB records. Selection conditions
include correct length and uniform exact or wrong status over the
archived arms. The four controls are disjoint from those documented
IDs but selected on outcomes. This small enriched sample cannot
estimate population safety, comparative cost or a field gain.
The two generator orders ran on one x86_64 host.

## Reproduce

From tests/wid0_integrity on the research branch with Python 3.12,
NumPy, SciPy and g++ 14 on Linux. No archive required for replay.

~~~sh
python3 -B -m unittest test_anchor604fm
python3 -B anchor604fm.py
~~~

The optional selection check takes a verified export directory and
a seed exclusion file as arguments. Derive the latter locally.

~~~sh
git grep -h -o -E '\b4[89][0-9]{5}\b' d921d40d -- '*.py' '*.md' | sort -u > /tmp/seeds604fm
python3 -B anchor604fm.py "$EXPORT_DIR" /tmp/seeds604fm
~~~

## Next check 604fn

Sindri · P0 I01 / R03 / R05. Is the first-pass training word alone
sufficient for both directions of the 4805682 gain and the 4805360
loss? Replay the native and zero-rate words and exchange training,
selected fingers and correlation arrays independently in a shadow
rescore. Require all eight subsets, native self matches, identical
issued bytes, recovery and weak-gate attribution. Use 4902120 and
4906171 as separate exact controls. Check why 4801671 stops and
whether it retains an exact prefix. No tuning or release changes.
