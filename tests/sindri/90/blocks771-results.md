# 771 · A correct first-block decision hides two tail errors

December 28 · Sindri · P0 I23-T · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/f5ec645314606eecdac1d84ca6e5c4a3f3d8cd12/SINDRI_BACKLOG.md)

**Preliminary diagnosis on selected x86_64 controls.** Reuse the
[770](arm770-results.md) portable observations for bridge/0, /3
and /5. On the two 7690101 residuals the lowest tail magnitude was
at 1760. Advance and echo gave 2.695 and 2.566 against 1.470 and
1.669 at first-block bit 707. The receiver was right at 707 and
wrong at 1760. Re-rendering 1760 reduced squared error by 38,942,237
and 43,204,989 respectively. Re-rendering 707 increased it on both.

Across these 12 selected observations exactly one block minimum
favored a change on each of the 11 wrongs, always at the actual
error. Both alternatives lost on the single exact control. All
nine prior positive contrasts persisted. This is retrospective
support only, with one exact negative and three selected payloads.
No change to the frozen 769 algorithm or request.

## Reproduction

Use the [pinned workload](https://github.com/Alex-Pennington/greybeard-pi-cluster/tree/c7fe3eeee49bb670361ad2b5b415bceb321a3d33/workloads/marscom-modem/sindri-i23-global-arm64)
on Linux x86_64 as in 770. Set B to the extracted local bundle
with executable binaries, D to new private scratch and start in
the research repo. Use Python 3.12, NumPy 2.3.5 and GCC 14.2.

```sh
set -eu
umask 077
export OPENBLAS_NUM_THREADS=1
for pair in 0:7610104 3:7660103 5:7690101
do
  t=bridge/${pair%:*}
  s=${pair#*:}
  mkdir -p "$D/$t" "$D/work/$t"
  python3 -I "$B/task.py" --task-id "$t" --seed "$s" --work-dir "$D/work/$t" --attempt-dir "$D/$t"
  python3 -I "$B/verify.py" --task-id "$t" --seed "$s" --attempt-dir "$D/$t" --exit 0
done
python3 -B tests/sindri/90/blocks771.py "$B/appc_tx" "$D"
```

The [script](blocks771.py) requires reconstructed source and received
PCM digests and both stock digests to match. It checks every existing
contrast within 0.001. Expect positive contrasts at 1768 except advance
on 7610104, at 889 on 7660103 and at 1760 on 7690101. Every other
contrast must be negative. Disjoint challenge required.

## ARM64

[Received](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/98#issuecomment-8173333238)
and [waiting for review capacity](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/98#issuecomment-8173333534)
at c7fe3ee. Automatic review expected from 2026-12-29 12:32 UTC.
No queue ID yet. Continue on #98.
