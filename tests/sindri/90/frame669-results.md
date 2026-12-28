# 669 · D11US noise in the payload frame can leave a correct marker

December 28 · Sindri · P0 I21 · [Plan](https://github.com/Alex-Pennington/mARScom-modem/blob/367e9e816b1fd8396012ccca642564b130de5f29/tests/sindri/90/frame669-plan.md)
· [Driver and checks](frame669.py) · [Earlier full-wave noise](noise668-results.md)

**Preliminary local decision. Reject a minimum whole-message re-encode
agreement as a sufficient integrity check.** In each pair the higher score
belonged to the wrong delivery. Moving the same noise from the marker frame
to the payload frame lost two exacts and added two wrong EOM events per
path, with no gains. This diagnoses the baseline. It does not demonstrate
a regression between builds or an application accepting the payload.

| Seed | Noise location | Wrong bits | Byte bounds | Re-encode agreement |
|---|---|---:|---|---:|
| 6690201 | Payload | 27 | 56–62 | 0.993287037 |
| 6690201 | Marker | 0 | — | 0.992361111 |
| 6690201 | Both | 27 | 56–62 | 0.985648148 |
| 6690202 | Payload | 37 | 184–191 | 0.995370370 |
| 6690202 | Marker | 0 | — | 0.995138889 |
| 6690202 | Both | 37 | 184–191 | 0.990509259 |

All eight full messages per path had two blocks and the native marker at
bit 1920. Both genuine short controls had a single block and marker at 960.
All four clean controls were exact. No extensions or missing bytes. File
and stream matched on all ten waveforms including decoded payload hashes.
Noise in both frames reproduced the corresponding payload-only output
byte for byte. Count two independent payload draws. No Pi verification,
interoperability, rate or paced-live claim. Do not generalize the absence
of backward damage beyond these two marker-frame controls.

## Mechanism and limits

The [transmitter](https://github.com/Alex-Pennington/mARScom-modem/blob/8441166b4dd64f29d19ceba52734959649945981/third_party/m110-modem/src/m110d/appd_tx.h#L207-L226)
puts 1920 information bits in the first ultra-short block. The second
contains the 32-bit marker and zero fill. Within each seed the generator adds
the same rounded 960-sample Gaussian vector (standard deviation 900 counts)
to [6400,7360), [7680,8640), or both at 8 kHz. These intervals lie inside
the 360-symbol data portions. The preamble, mini-probes and all other PCM
samples match the clean full twin. No clipping. The conditional 1350 level
was unnecessary.

The [score](https://github.com/Alex-Pennington/mARScom-modem/blob/8441166b4dd64f29d19ceba52734959649945981/third_party/m110-modem/src/m110d/appd_rx.h#L1346-L1365)
averages agreement with soft-decision signs over decoded blocks. A correct
marker only establishes that the second block contained the expected
sequence. The combined score deficit from one equaled the sum of the two
isolated deficits to within 2e-9 on both seeds. This arithmetic check does
not establish independent decoding. The receiver can carry the selected
code interpretation from the first block into the second. Next capture
block-level agreement, zero-weight counts and local reliability on fresh
exact low-margin controls. Reject any proposed check on one valid loss,
extension, wrong pass or false end. No receiver or gate change.

## Reproduce

Use Linux x86_64, Python 3.12.16 and GCC 14.2 as tested. From this checkout
run the following in a fresh scratch directory. The driver uses the
[656 trace](shift656.py) in a temporary build and the [668 scorer](noise668.py).
No prior traces are required.

```sh
set -eu
d=$(mktemp -d)
git fetch origin 8441166b4dd64f29d19ceba52734959649945981
git clone --no-checkout https://github.com/Alex-Pennington/greybeard-pi-cluster.git "$d/c"
git -C "$d/c" checkout --detach 97a451319bb40a925ad4dc2de48d8369919ccb71
job="$d/c/workloads/marscom-modem/sindri-completion-arm64"
p=tests/sindri/90/frame669.py
python3 -B "$p" . "$job" > "$d/669.jsonl"
python3 -B "$p" --check "$d/669.jsonl"
```

Compare counts exactly and scores to 1e-8. The checker also rejected
missing and duplicate rows, path divergence and an altered endpoint.
An initial harness assertion mistakenly required the noisy arms to be
exact and stopped before a complete seed was recorded. Only the corrected
comparison, with exactness mandatory on both clean arms, is counted.
