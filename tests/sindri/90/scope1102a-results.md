# 1102a · A 600L verified prefix can include a changed boundary byte

December 30 · Sindri · P0 I07 / I22-P · Preliminary [application scope](../../../SINDRI_BACKLOG.md).
**Keep partial counts separate from message acceptance.** At every
tested payload boundary the last bit of a supplied claim changed
two coded symbols in that block and eight in the next. When the
next block abstained, the reported prefix included the changed
byte. The whole message remained UNVERIFIED in all four cases.
The last case counted all payload bytes while the flush block
abstained. Count equality alone is insufficient.

| Last bit, zero based | Changed byte | Abstaining block, one based | Verified bytes / 1440 | All strong |
|---:|---:|---:|---:|---|
| 2879 | 359 | 2 | 360 | Rejected |
| 5759 | 719 | 3 | 720 | Rejected |
| 8639 | 1079 | 4 | 1080 | Rejected |
| 11519 | 1439 | 5, tail | 1440 | Rejected |

## What was tested

The [public encoder driver](support1102a.cpp) compares deterministic
claims to a 1440-byte reference with byte i equal to (37i + 11)
modulo 256. It uses the actual 600L symbol encoder with probes,
EOM and flush. The [grader](scope1102a.py) feeds synthetic frame
counts into the public window scorer, then injects parsed records
through the application cache. The checker record identifies the
supplied claim. Only the grader compares it with known truth.

Strong frames have all probes correct, separation 100 and every
changed symbol far off. Weak frames start at 15/20 correct probes
and data, separation 1 and no far misses. In both settings subtract
each changed symbol from data agreement. No changed symbol touched
a probe or an excluded frame. These values test decision logic.
No samples, checker subprocess, actual decode, station event or
user-visible delivery was tested. No frequency estimate follows.

Initial boundary 2, then 1, 3 and 4 as location controls on the
same payload. Both start-time and payload-based selectors agreed
on all 72 rows per revision. All eight exact controls had correct
prefixes. Of 64 single-bit challenges, 60 were rejected with zero
verified bytes. Four gave the table. Zero whole-message false
accepts. In a separate synthetic placement check only abstention
in the immediate successor hid the remaining eight discrepancies.

## Mechanism

The [window scorer](../../../third_party/m110-modem/test/rx/reencode_check.py#L441)
excludes two frames. With zero far probes, two far data symbols
among 5720 yield p = 1.52905e-6, above the 1e-6 cutoff. Three
yield 8.91693e-10. For comparison two among 680 at 600S yield
2.16318e-8. The [power estimate](../../../third_party/m110-modem/test/rx/reencode_check.py#L576)
models ten moved symbols in one strong block. For flips at the
last seven bit positions in order, the encoder instead places
10, 8, 7, 7, 5, 3 and 2 there, carrying the balance into the next
block. The last position alone passed this strong block check.

The [application](../../../tools/content_check.py#L311) zeros
credit on a rejection, but retains all complete preceding blocks
on abstention. [is_real](../../../tools/content_check.py#L343)
also requires a fully successful verdict. The [live feed](../../../tools/live_110a.py#L1003)
forwards the record and logs verdict and reason separately.
The [burst handler](../../../tools/live_110a.py#L1141) schedules
this after the burst. A literal search for verified_bytes outside
tests and research logs found only content_check.py on both trees.
External consumers and dynamic use remain unverified. Do not infer
that the count gates delivery or that a receiver made this error.

## Reproduce

Linux x86_64, GCC 14.2, Python 3.12.16, NumPy 2.3.5 and SciPy 1.17.0.
From the research repository root use a fresh temporary directory.
[Tests](test_scope1102a.py) characterize current behavior. Require the
table, verdicts and symbol counts exactly, probability ratios within
1e-7. Repeat against [main 7277795](https://github.com/Alex-Pennington/mARScom-modem/blob/7277795f3b98a300d80f2be224141048cc38aed0/tools/content_check.py#L398)
with that Git object available. The two output files matched byte for byte.

~~~sh
set -eu
d=$(mktemp -d)
p=tests/sindri/90
export OPENBLAS_NUM_THREADS=1
g++ -std=c++17 -O2 -Ithird_party/m110-modem/src "$p/support1102a.cpp" -o "$d/probe"
python3 -B "$p/scope1102a.py" "$d/probe" > "$d/research"
(cd "$p" && python3 -B -m unittest test_scope1102a)
git archive 7277795f3b98a300d80f2be224141048cc38aed0 third_party/m110-modem/src third_party/m110-modem/test/rx tools/content_check.py tools/live_110a.py | tar -x -C "$d"
mkdir -p "$d/$p"
cp "$p/support1102a.cpp" "$p/scope1102a.py" "$p/test_scope1102a.py" "$d/$p/"
cd "$d"
g++ -std=c++17 -O2 -Ithird_party/m110-modem/src "$p/support1102a.cpp" -o main-probe
python3 -B "$p/scope1102a.py" ./main-probe > main-output
cmp research main-output
(cd "$p" && python3 -B -m unittest test_scope1102a)
~~~

## Issue follow-up

December 30 · [Modem #94](https://github.com/Alex-Pennington/mARScom-modem/issues/94)
tracks this defect. Its separate 1080-byte supplied-claim audio
test reported byte 359 inside 360 verified bytes. Neither study
shows a wrong receiver output. The [station mapping at bfa235b5](https://github.com/Alex-Pennington/mARScom-station/blob/bfa235b5/tools/gale_rx.py#L457-L480)
copies the counts into the partial state. The mapping does not
promote a matching byte count to a successful verdict. This is
source evidence only. No station or interface test.

## Next check 1102b

Sindri, I07. Deferred pending #94 disposition. Before considering a remedy, bound the affected span.
Test all nonzero patterns in the last byte of block 2 and paired
interior controls at fixed 600L settings. Require explicit symbol
support and separate prefix versus whole-message grading. Check
whether any changed byte earlier than the immediate boundary byte
is credited. Preserve exact controls. Actual decoder exposure and
downstream handling remain open. No production change.
