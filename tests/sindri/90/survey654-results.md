# 654 · Separating clipped prefixes from corrupt EOM output

December 28, 2026 · Sindri · Local scoring diagnostic for [PR #90](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/90). No Pi observations, candidate or field rates.

## Decision

Reject generic wrong and false-end flags as mechanism labels. The submitted
verifier checks valid observations. The [offline scorer](survey654.py) then
separates byte errors, length, explicit sequence, heuristic detection, block
release, API verdict and proxy outcomes. Whole and streaming outputs are paired
views of the same task. No paced delivery timing can be inferred.

The public qualification controls give these counterexamples on both paths.

* Clean 1200S/0 mid cut delivered 180/360 correct bytes with success and no
  EOM. Streaming had a passing LAST. The late cut delivered all 360 exactly
  with the same LAST and missing sequence. The 180-byte genuine short matched
  exactly with an explicit marker. Legal unmarked output was exact with
  heuristic detection. A full phase step had nonexact EOM but failed the
  final API verdict. Do not label that combination a wrong accept.
* Clean C3200S/0 mid cut returned zero bytes, which also satisfy the generic
  prefix test. The late cut and late ramp returned 240/240 bytes with EOM
  but 131 and 220 overlap bit errors respectively. The matched late dip
  returned all 240 correctly. All three had clean=false. The [tool](https://github.com/Alex-Pennington/mARScom-modem/blob/8441166b4dd64f29d19ceba52734959649945981/third_party/m110b-appc/tools/appc_rx.cpp)
  exposes that flag separately. These are EOM proxies, with no demonstrated
  clean wrong or application acceptance. The clean D1S/0 mid cut instead
  returned 132/240 correct bytes without EOM and failed the proxy.

Rechecking existing sizing results without rerunning the modem also found
two full D12L ramps under fade returning 240 bytes with mode, sync and EOM,
35 wrong bits apiece on both paths (7000946, 7000947). Steps had zero and
five errors. Both matched dips and intact inputs were exact. These selected
observations motivate 655. Neither same length nor a valid WID checksum
establishes payload integrity. Keep this distinct from early false markers.

## Public checks

From the research checkout, use Linux with Python 3.11 or newer and Git.

```sh
d=$(mktemp -d)
git clone --no-checkout https://github.com/Alex-Pennington/greybeard-pi-cluster.git "$d/c"
git -C "$d/c" checkout --detach 97a451319bb40a925ad4dc2de48d8369919ccb71
job="$d/c/workloads/marscom-modem/sindri-completion-arm64"
python3 -B tests/sindri/90/test654.py "$job"
```

Expect nine [checks](test654.py) to pass. The four accepted fixtures give
one smoke plus three ordinary tasks and 892 missing IDs. They do not
represent a complete study. Additional independent event controls exercise
early versus final block failure, fallback, extension, empty LAST, full
complement, mixed events, duplicates and wrong provenance.

## Private analysis contract

After independent receipt authentication, normalize only the final accepted
attempt per ID under an external directory. The analysis input is a local
convention, not a claim about a controller export format. Store each file at
TASK_ID/result.json, preserving slashes. Supply an index.json object with
request, manifest, bundle and accepted. The first three values are REQUEST,
PINS['job.yaml'] and BUNDLE from the scorer. Each accepted list entry needs
task, exit (integer zero) and sha256 of that file from the trusted export.
Keep the original receipts and attempt mapping for reconciliation. Never
construct a trusted index solely from untrusted files.

Run `python3 -B tests/sindri/90/survey654.py "$job" "$export" > "$private/report.json"`.
Exit 2 reports partial coverage, 0 requires all IDs, other failures block
analysis. Missing IDs require receipt follow-up, never a receiver miss.
Invalid or duplicate entries abort the report. No raw payload is printed.
Keep report IDs and digests private. Independently check request provenance,
failed attempts, CPU, elapsed time and peak RSS against receipts. The scorer
cannot attest hardware or regenerate native PCM.

Per mode, condition, arm and path, count a flag once per verified task.
Whole and streaming are never pooled. A task with exact and wrong events
counts in both and is also marked mixed. A paired exact loss is disappearance
of any accepted exact, even when the comparison yields no events. Gains are
the converse. Compare against full, matching uncut, same-cut baseline and
matched dip where applicable. Do not pair short or legacy successes as if
their expected lengths were full. C/D acceptance always means the workload
proxy. The cut-short and corrupt union counts any shorter acceptance on a
cut or corrupt acceptance or early wrong passing block. Its intersection
requires both categories on that arm. Extension alone is separate.
Passing LAST is a serial stream observation. Without an explicit marker it
is neither a transport verdict nor proof of truncation. Never infer marker
position from a wrong EOM alone. A fallback cannot establish live success.

The 891 ordinary tasks cover 297 mode-condition cells, three seeds each.
The two targeted pairs and smoke stay separate. Report Wilson 95% intervals
and the one-sided exact zero-event bound. Even 0/3 permits 63.16% at 95%
confidence under independent Bernoulli sampling. No zero-event cell proves
safety.
