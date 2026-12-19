# Conformance performance tables

Machine-readable copies of the performance tables of MIL-STD-188-110A, 110B (serial tone
and Appendix C) and 110D. They are the input to the conformance test plan (Step 1,
Alex-Pennington/mARScom-modem#2; plan text in greybeard-ale-public#77). Only extracted
values and citations are here. No source document is copied into the repo.

The tables are JSON, not YAML: the repo does not use PyYAML, so the files are `110A.json`,
`110B.json` and `110D.json`. `check_tables.py` validates them (standard library only):

    python3 -I conformance/tables/check_tables.py
    python3 -I tests/test_conformance_tables.py

## Row counts

| File | Rows | Tables used |
|---|---|---|
| 110A.json | 11 | Table XX |
| 110B.json | 25 | Table XX; Table C-XVII; clauses C.6.3 and C.6.4 |
| 110D.json | 80 | Table XVI; Table C-XVII; C.6.3, C.6.4; Table D-LXIV; Table D-LXV; D.6.4, D.6.5; Table F-V |

## Schema

Each file is `{"edition", "schema", "rows": [...]}`. A row has these fields.

| Field | Meaning |
|---|---|
| `id` | Stable unique id. Serial rows: `<edition>-<rate><Z or L>-<channel>`, `Z` = no interleaver (4800), `L` = long. Others: `<edition>-<appendix letter>-...`. |
| `edition` | `110A`, `110B` or `110D`. |
| `table` | Table number or clause the row comes from. |
| `kind` | `ber` (compare BER with `max_ber`) or `sync` (Doppler shift test: hold synchronization, no BER test). |
| `rate_bps` | User data rate. Null where it depends on WID and bandwidth (110D Appendix D). |
| `interleaver` | `none`, `long` or `very-long` (72-frame). |
| `waveform` | Null, or `{wid, bandwidths_khz, preamble, ...}` for 110D Appendices D and F. |
| `channel` | `model`, `reference`, `n_paths`, `path_delays_ms` (relative to first path), `equal_power`, `fading`, `fading_type`, `fading_bw_hz_2sigma`, `freq_offset_hz` (number, null, or the triangle sweep object), optional `name`, `notes`. |
| `snr_db` | Required average SNR. |
| `snr_bandwidth` | Bandwidth in which signal and noise power are both measured. |
| `max_ber` | Maximum coded BER, a float. Null for `sync` rows. |
| `min_duration_s` | Test duration the standard states, else null. |
| `duration_kind` | `minimum` ("at least"), `exact`, `nominal` ("should be"), or null when `min_duration_s` is null. |
| `min_bits`, `max_errors_at_min_bits` | Derived: `rate_bps x min_duration_s`, and floor(`max_ber` x `min_bits`). Null unless rate, duration and BER are all present. The checker recomputes them. |
| `source` | `{document, revision, date, page (printed), pdf_page, table}`. |
| `corroborated_by` | Optional list of further sources giving the same row (110B serial rows cite 110A). |
| `exceptions` | Optional text of the "Exceptions" column (Table D-LXIV). |
| `notes` | Text. A null duration carries a note. |

## Sources

| Document | Revision and date | Distribution | How obtained |
|---|---|---|---|
| MIL-STD-188-110A | 30 September 1991, basic | A, approved for public release (cover) | Library copy is a web-page printout of a decoder description, not the standard. Standard fetched from everyspec.com (MIL-STD-188-110A_18666), an image-only scan. Read by OCR (tesseract) and Table XX checked against the page image. |
| MIL-STD-188-110B | 27 April 2000, basic (superseded 110A) | A (cover) | Library copy read with pdftotext; Table XX and Table C-XVII checked against the page images. The file's PDF title reads "First TAC Draft" while the cover reads 27 April 2000; the cover date is cited. |
| MIL-STD-188-110D | 29 December 2017, basic (superseded 110C w/CHANGE 1, 3 January 2012) | A (cover) | Not in the library. Fetched from everyspec.com (MIL-STD-188-110D_55856). Tables XVI, C-XVII and D-LXIV checked against page images (D-LXIV is an image with no text layer). Table D-LXV, Table F-V and the Doppler clauses were read from the text layer only. |

Change notices: none was found for 110B or 110D on everyspec.com, but the DLA ASSIST
database was not searched, so absence is not confirmed. MIL-STD-188-110C and its CHANGE 1 are
in the library and are not tabulated: the plan covers A, B and D, and 110D supersedes 110C.

### Document withheld

The JITC "MIL-STD-188-110B Conformance Test Procedures" (July 2004), the library's
`110b_test_plan.pdf`, carries no distribution statement on its cover or anywhere in its text.
It cannot be shown to be "A / approved for public release", so no value from it is in this
repo and no row cites it. Plan Step 1.1 says the procedure wins where it differs; that rule is
not applied here. The lead holds a list of what the procedure adds and where it differs, and
decides whether it may be published. Until then, rows whose standard gives no duration carry
`min_duration_s` null.

## Differences between the editions

Standard against standard (no procedure is used):

- 110B Table XX repeats 110A Table XX line for line. Only the channel reference changes: CCIR 549-2 (110A) to ITU-R F.520-2 (110B).
- 110D Table XVI repeats the same eleven lines. It drops the "per ITU-R F.520-2" note, points to its Appendix E for the simulator, and adds 1 dB to the SNR for a modem embedded in a radio.
- The ITU-R Poor channel SNR in the high rate table changed. 110B Table C-XVII (9600, 8000, 6400, 4800, 3200 bps): 33, 28, 24, 20, 15 dB. 110D Table C-XVII: 31, 27, 23, 19, 14 dB. AWGN values are unchanged (27, 21, 19, 16, 13, 9 dB). 110D calls the waveform "MDR" and adds embedded and mismatched-modem allowances.
- 110D adds Appendix D (wideband, Table D-LXIV, D-LXV) and Appendix F (2-ISB, Table F-V). 110A and 110B have neither.

Allowances in the standards that do not apply to a same-modem baseband simulator run, and are
recorded in `notes`, not applied to `snr_db`: +2 dB for frequency hopping (110A, 110B), embedded-modem
increases (110D), +1 dB for non-identical modems (110D C and D).

## Plan section 8 check (600L)

Reference example: 600L, one hour of data, about 2,160,000 bits, 21 bit errors or fewer.

It matches. Row `110B-600L-2f-2ms-1hz` (and the same row in 110A and 110D) is 600 bps, long
interleaver, 2 Rayleigh paths, 2 ms, 1 Hz fading BW, SNR 7 dB in 3 kHz, coded BER 1.0E-5.
600 bps x 3600 s = 2,160,000 bits. 1.0E-5 x 2,160,000 = 21.6, and the count is a whole number,
so 21 errors or fewer pass (21 gives 0.97E-5, 22 gives 1.02E-5). The standard does not state
the one-hour duration for this row, so the duration is the plan's choice and the table row
holds null. `tests/test_conformance_tables.py` asserts the 2,160,000 and 21 figures.

## Ambiguous or missing

- Serial rows (110A Table XX, 110B Table XX, 110D Table XVI) state no test duration or bit count.
- "Maximum interleaving period" is read as the long interleaver (110B Table X). 4800 bps is uncoded with no interleaver and has none in Table X.
- Table XX prints "1.0 E-3" for 4800 (both rows) and 2400 bps, 5 Hz: the BER limit is not 1.0E-5 on those three rows. The 110B and 110D text layers show "l" for "1" in places; every value was read from the page image.
- C.6.3 and D.6.4 (Doppler shift) give "2 ms delay spread" and "1 Hz fading BW" but not the path count. Two paths are assumed. These rows are `sync` rows.
- Table D-LXIV covers "all bandwidths" and gives no rate. The `waveform.bandwidths_khz` list follows D.6.4 (3, 6, 9, 12, 24, 48 kHz) and the table's exceptions (WID 4 not in 9 or 18 kHz, WID 13 3 kHz only). SNR is measured "in the specified bandwidth", not 3 kHz.
- Two D-LXIV exceptions name one channel (WID 0 "9 kHz Poor channel only", WID 10 "24 kHz Poor channel only"). The `exceptions` field repeats on both the AWGN and Poor row of that WID.
- D.6.1 says the Poor channel complies with ITU-R F.1487 Mid-Latitude-Disturbed, and the table text gives 2 paths, 2 ms, 1 Hz two-sigma BW. The table text is used. Whether F.1487's Doppler spread equals this two-sigma BW was not checked.
- D.6.2 says the static test period "should be" 10 minutes and BER "no more than 1.0E-5", yet allows "BER < 1e-5" across up to 3 opportunities. Recorded as printed.
- 110D Table F-V cites Appendix H for the simulator and "Table F-xyz" in the embedded-modem sentence. Appendix E is used. 110D Appendix E also says it is a nonmandatory part of "MIL-STD-188-110B". These are editorial errors in 110D.
- Table F-V bit counts assume the stated user rate over both sidebands.
- Not tabulated: the 39-tone Table B-XII (110B, 110D) and the wireline and FSK clauses. The task named serial tone and Appendix C.
