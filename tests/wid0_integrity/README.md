# Matched WID 0 integrity replay

Read PLAN.md before evaluating anything. The original fixture and headers remain unchanged. The build uses a scratch copy of the maintained synthetic transmitter, channel and receiver. Only the trace hooks and the fixture parameters change. Both native builds explicitly set the auxiliary finger factor. Each worker independently decodes the first-pass observations, checks every stock bit against native output, then tests wider traceback on factor 2. The stock final decision comes from native refinement. This workload measures a receiver-side veto applied to that decision. It cannot establish cross-platform RF frontend parity.

## Build the shared worker ZIP

Use a fresh directory outside the checkout. The submission builder used Debian x86_64, g++ 14.2.0, glibc 2.41 and Python 3.12. Use identical sources and tools. Exact binary64 observations are serialized as hexadecimal strings. If the ZIP digest differs, stop and resolve toolchain or input drift with the submitter. Never substitute a differently built archive under the reviewed pin.

```sh
set -eu
repo=$(git rev-parse --show-toplevel)
scripts="$repo/tests/wid0_integrity"
build=$(mktemp -d)
cd "$build"
python3 "$scripts/generate.py" "$repo" --panel
python3 "$scripts/bundle.py"
mkdir replay
cp "$scripts/check.py" "$scripts/report.py" replay/
python3 -m zipfile -e wid0.zip replay
cd replay
python3 check.py
python3 report.py local
```

The smoke uses synthetic seed 4540999, SHORT at +8 dB. Require both outputs to be exact at bit 432 with no veto. To resume generation after interruption, use the same build directory and pinned checkout. Finished input files publish by atomic rename. The reviewed ZIP hash is the final content check. Do not reuse a directory across revisions. Bundles, generated observations, receipts, build trees and per-task outputs stay outside Git.

## Interpretation

Each of 24 panel tasks covers one seed and all 16 conditions. The smoke task is excluded from inference. Python 3.10+ and the standard library suffice on the workers. The control and the candidate consume the same seeded input. The EOM boundary and bytes must agree with native output. A missing report includes header or acquisition failure. The guarded arm records a veto separately. A decodable prefix does not establish exact delivery. The verifier recomputes the complete ordered evidence from the immutable input and rejects any byte difference.

After the controller verifies all receipts, export result.json under each task ID in separate ARM and x86 roots. Run `python3 tests/wid0_integrity/report.py ARM_DIR X86_DIR` from the pinned checkout. It checks architecture parity and counts each matched pair once. Review the CPU, memory and time receipts separately. Report per-cell outcomes, paired changes and bootstrap intervals in percentage points. Replaying a self-loop twice provides no additional independent seeds.
