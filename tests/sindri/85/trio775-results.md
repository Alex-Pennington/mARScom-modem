# 775 · Buffered direct retry suppresses a later exact burst

December 28 · Sindri · P0 I25 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/65a32d9933161a352efb7816612c772999a07404/SINDRI_BACKLOG.md) · [Reported risk](https://github.com/Alex-Pennington/mARScom-modem/issues/85#issuecomment-8173844286)

**Confirmed on the [landed code](https://github.com/Alex-Pennington/mARScom-modem/blob/7277795f3b98a300d80f2be224141048cc38aed0/third_party/m110b-appc/src/appc_rx.cpp#L2647-L2654).**
Keep the default off. Both buffered opt-ins lose the clean third
burst on 4 of 12 synthetic inputs, including 2 with the default
report limit. No new wrong clean deliveries. No streaming test.
Stock delivered all 12 thirds. The first report stayed identical
within each input, including bits, bytes and JSON. Both opt-ins
take the same direct path at the strong middle detection.

| Condition | Limit | Stock exact | Direct exact | Probes exact |
|---|---:|---:|---:|---:|
| Full sync outside extended interval | 2 | 2/2 | 0/2 | 0/2 |
| Same with middle muted | 2 | 2/2 | 2/2 | 2/2 |
| Full sync inside extension | 1000 | 2/2 | 2/2 | 2/2 |
| Partial sync inside extension | 1000 | 2/2 | 0/2 | 0/2 |
| Same with middle muted | 1000 | 2/2 | 2/2 | 2/2 |
| Partial sync outside extension | 1000 | 2/2 | 2/2 | 2/2 |

Two disjoint payload seeds 7750201–202 after discovery on
7750101–102. The six conditions share data within seed. This
constructed example shows reachability, not incidence. The opt-ins
are correlated and should not be pooled. This is outside the earlier
two-burst gain panel. All 49 remain protected and unmodified.

## Mechanism

At 9600 Hz use three native 3200S transmissions. Cut the first two
640-byte messages after the preamble, three frames and 32 samples.
Under both opt-ins the unclean middle at 7024 is emitted, filling
slot two. Even at default capacity it extends the busy end from
20768 to 25392. The third starts at 22648 or 26048. Blanking the
first 151 sync symbols leaves a detectable 0.415669 peak. Stock
accepts this outside its original interval. Inside the extension,
direct requires 0.82 and probes at least 0.45. Moving the same weak
burst outside restores it. Full sync also succeeds inside. All exact
thirds have clean EOM and the expected 512 bits and 64 bytes.

## Reproduction

From the research checkout with the main commit available, Linux
x86_64, Python 3.12, Git and GCC 14.2, use a private log.

```sh
set -eu
umask 077
git fetch origin main
log=$(mktemp)
p=tests/sindri/85/trio775.py
python3 -B "$p" . > "$log"
python3 -B "$p" check "$log"
```

[Driver](trio775.py) archives the pinned receiver without edits.
Require the table and 36 verified rows. Columns are seed, case,
policy (0 off, 1 direct, 2 probes), emitted count, exact third,
wrong clean count, unclean middle count, first and middle ends
(−1 if missing), third join and third metric (0 if missing).
Next isolate the state update from emission and test whether a
clean middle can produce the same capacity conflict.
