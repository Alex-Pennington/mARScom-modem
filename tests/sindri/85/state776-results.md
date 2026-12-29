# 776 · Preserving the busy end restores weak thirds but cannot protect report capacity

December 28 · Sindri · P0 I25 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/5108aecc1cdc371603d77b444e2dd2dc87da62f7/SINDRI_BACKLOG.md)

**Reject busy-end preservation alone.** On two new seeds a scratch
build holding the old busy end only after an unclean retry restored
both weak thirds at default capacity. It still lost every third at
limit two. A complete, clean middle transmission also displaced an
exact third at limit two. In this case aggregate clean counts hide
a change of message identity. Requiring a retry to be clean cannot
by itself guarantee retention of stock deliveries.

| Middle and third | Limit | Off exact thirds | Each opt-in | Each with end held |
|---|---:|---:|---:|---:|
| Truncated, full sync | 2 | 2/2 | 0/2 | 0/2 |
| Truncated, weak sync | 1000 | 2/2 | 0/2 | 2/2 |
| Complete, full sync | 2 | 2/2 | 0/2 | 0/2 |
| Complete, full sync | 1000 | 2/2 | 2/2 | 2/2 |

The complete middle was exact for both opt-ins in 4/4, absent with
recovery off. Both builds kept the first report. All original reports
matched between builds in order, including native JSON with normalized
index and all bits. Each added third matched stock. Zero new wrong
clean events. Buffered x86_64 synthetic cases only. The two opt-ins
share the direct path and each seed shares its payloads across cases.
No production edit, candidate submission or replay of the 49.

## Reproduction

Use the [775 prerequisites](trio775-results.md#reproduction).
[Driver](state776.py) builds 7277795 twice from an archive. It
uses 7760101–102, either the original cut or a full independent
64-byte middle with limiting slots tested separately. For an unclean
in-busy event the second build skips only the busy-end update,
keeping the native emission, EOM and slot accounting intact.

```sh
set -eu
umask 077
git fetch origin main
log=$(mktemp)
p=tests/sindri/85/state776.py
python3 -B "$p" . > "$log"
python3 -B "$p" check "$log"
```

Require the table and all 48 rows. The first two columns identify
build and complete middle (0/1), then the 775 columns follow. The
middle column now counts either kind. End is the reported end,
independent of the internal busy boundary. Next test whether the
middle can also be lost under the last-clean rule when several
valid following transmissions fit inside the first busy interval.
