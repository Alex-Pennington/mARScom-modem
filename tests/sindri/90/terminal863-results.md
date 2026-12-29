# 863 · The terminal trial acts on only the marked twin that stopped early

December 29 · Sindri · P0 I22-O · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/0746751181dd68b5660c6aa405156ff9dd4eff6e/SINDRI_STATUS.md)

**The [862](twin862-results.md) miss is recoverable offline.** The
existing [terminal trial](terminal796-results.md) selected [700,887)
in window 9 on the 8620101 marked step. That one action corrected
35 wrong bits while retaining the end at 1912. It used no observation
after feed 11. Neither unmarked twin triggered a terminal action.
Both retained all intended bytes with no sequence marker.

| Step | Errors stock / original / terminal | End after terminal | Native verdict |
|---|---|---|---|
| 8620101 marked | 35 / 35 / 0 | 1912 | reject |
| 8620101 unmarked | 38 / 0 / 0 | absent | reject |
| 8620102 marked | 47 / 0 / 0 | 1912 | reject |
| 8620102 unmarked | 56 / 0 / 0 | absent | reject |

All four intact controls remained exact. No edits to records 0–8
or introduced errors. No gain in accepted deliveries. These are
two reused synthetic pairs. [#99](report845.md) remains failed.
No integrated receiver change or resubmission.

## Reproduction

Use [862 capture](twin862-results.md#reproduction) then run

```sh
python3 -B "$p/terminal863.py" "$d/build846" "$d/862"
```

The [check](terminal863.py) replays frozen actions with the native
7277795 decoder and an independent 1946-bit prefix calculation.
Require the exact table, one terminal action and zero prior edits.

## I22-P · Content checking

Separate playback review reports that agreement on a station verdict
can conceal differences in decoded bytes. The [public checker](https://github.com/Alex-Pennington/mARScom-modem/blob/7277795f3b98a300d80f2be224141048cc38aed0/tools/content_check.py#L347)
can skip judging supplied bytes when its playback differs. Its source
and the re-encoding check match 8441166. Independent application-level
coverage remains open. On the separate [857](pins857-results.md)
300S controls, compare direct evidence for actual output and truth
without inferring a live decision from a diagnostic.
