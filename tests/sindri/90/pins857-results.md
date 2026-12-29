# 857 · Two stock revisions accept corrupt intentionally unmarked payloads

December 29 · Sindri · P0 I22-O · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/57ff8f588429b4d36d8c962a2c5d5b03428be601/SINDRI_STATUS.md)

**Confirmed in the native file and block APIs.** Both 8441166 and
7277795 accepted the [856](chunk856-results.md) failure and one of
two fresh step cases. Both revisions exposed the same incorrect
bytes in a passing record at input sample 412800 (8.600 s).
The API returned all records and final success without a marker,
which the transmitter deliberately omitted. Count only corruption
within the intended 269 bytes. A final zero padding byte is expected.
This failure cannot be attributed to the newer revision. No live
service, over-the-air or frequency estimate.

| Seed | Shift ms | Stream / file wrong bits | Shared wrong bits | Stream record 10 dB | Both accept |
|---|---:|---|---:|---:|---|
| 8560102 replay | 3770 | 38 / 38 | 38 | 0.903989 | yes |
| Same payload | 3790 | 38 / 38 | 38 | 0.903804 | yes |
| 8570101 fresh | 3770 | 64 / 62 | 61 | 0.256822 | no |
| 8570102 fresh | 3770 | 67 / 66 | 66 | 1.191652 | yes |

The fresh wrong pass started at bit 1800, byte 225. The replay
started at 1808, byte 226. Both used Gaussian sigma 9000. The seven
controls (three intact, four dips) had exact payloads and expected
padding. The two shifts of 8560102 use one draw. Only two new payloads.
Stream and file agreement would pass the replay with all 38 errors.
Do not infer a missed marker, rely on agreement alone or reject all
unmarked signals. This is a separate condition within I22-O.

## Reproduction

Use [856 capture](chunk856-results.md#reproduction) with the [847
caller](caller847-results.md#reproduction). The older revision replaces
only the pinned extraction in the caller build. No changes to RX or
TX engines. Use Linux x86_64, GCC 14.2 and Python 3.12.

```sh
sed 's/7277795f3b98a300d80f2be224141048cc38aed0/8441166b4dd64f29d19ceba52734959649945981/' "$p/caller847.sh" | bash -s -- "$d/build857"
python3 -B "$p/pins857.py" capture "$d/build846" "$d/build847" > "$d/857"
python3 -B "$p/pins857.py" "$d/build847" "$d/build857" "$d/856" "$d/857"
```

The [driver](pins857.py) verifies both revisions against the observer
and compares all early caller records and positions. The [independent
renderer](visibility851.py) checks frozen PCM hashes. Require the
exact table and scores within 0.00001 dB. Next test whether the
original replay clears the accepted 8570102 prefix by the release
point, without new bits or false endings, including the previously
unchecked tail. Keep release and any offline correction separate.
