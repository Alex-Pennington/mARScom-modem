#!/usr/bin/env python3
"""Validate the conformance performance tables (110A.json, 110B.json, 110D.json).

Standard library only. The tables are JSON because the repo does not use PyYAML.
Exit 0 when every file passes, 1 otherwise. See README.md for the schema.
"""
import json
import math
import sys
from decimal import Decimal, ROUND_FLOOR
from pathlib import Path

HERE = Path(__file__).resolve().parent
EDITIONS = ("110A", "110B", "110D")
KINDS = ("ber", "sync")
DURATION_KINDS = (None, "minimum", "exact", "nominal")

ROW_KEYS = {
    "id": str, "edition": str, "table": str, "kind": str,
    "rate_bps": (int, type(None)), "interleaver": str,
    "waveform": (dict, type(None)), "channel": dict,
    "snr_db": (int, float), "snr_bandwidth": str,
    "max_ber": (float, type(None)),
    "min_duration_s": (int, type(None)), "duration_kind": (str, type(None)),
    "min_bits": (int, type(None)), "max_errors_at_min_bits": (int, type(None)),
    "source": dict, "notes": str,
}
OPTIONAL_KEYS = {"corroborated_by": list, "exceptions": (str, type(None)),
                 "procedure_source": dict, "test_pattern": str}
CHANNEL_KEYS = ("model", "reference", "n_paths", "path_delays_ms", "equal_power",
                "fading", "fading_type", "fading_bw_hz_2sigma", "freq_offset_hz")
SOURCE_KEYS = ("document", "revision", "date", "page", "pdf_page", "table")


def max_errors(rate_bps, duration_s, max_ber):
    """Largest error count that still meets max_ber over rate_bps x duration_s bits."""
    bits = rate_bps * duration_s
    limit = (Decimal(repr(max_ber)) * bits).quantize(Decimal("0.000001"))
    return bits, int(limit.to_integral_value(rounding=ROUND_FLOOR))


def check_source(src, where, errs):
    for k in SOURCE_KEYS:
        if k not in src:
            errs.append(f"{where}: source missing '{k}'")
        elif src[k] in (None, ""):
            errs.append(f"{where}: source '{k}' is empty")


def check_row(row, edition, errs):
    rid = row.get("id", "<no id>")
    where = f"{edition} {rid}"
    for key, typ in ROW_KEYS.items():
        if key not in row:
            errs.append(f"{where}: missing '{key}'")
        elif not isinstance(row[key], typ) or isinstance(row[key], bool):
            errs.append(f"{where}: '{key}' has type {type(row[key]).__name__}")
    for key, typ in OPTIONAL_KEYS.items():
        if key in row and not isinstance(row[key], typ):
            errs.append(f"{where}: '{key}' has type {type(row[key]).__name__}")
    unknown = set(row) - set(ROW_KEYS) - set(OPTIONAL_KEYS)
    if unknown:
        errs.append(f"{where}: unknown keys {sorted(unknown)}")
    if errs and any(e.startswith(where) for e in errs):
        return
    if not rid.startswith(edition + "-"):
        errs.append(f"{where}: id must start with '{edition}-'")
    if row["edition"] != edition:
        errs.append(f"{where}: edition field is {row['edition']}")
    if row["kind"] not in KINDS:
        errs.append(f"{where}: kind {row['kind']}")
    if row["kind"] == "ber":
        if row["max_ber"] is None or not 0 < row["max_ber"] < 1:
            errs.append(f"{where}: BER row needs 0 < max_ber < 1")
    elif row["max_ber"] is not None:
        errs.append(f"{where}: sync row must have max_ber null")
    if row["duration_kind"] not in DURATION_KINDS:
        errs.append(f"{where}: duration_kind {row['duration_kind']}")
    if (row["min_duration_s"] is None) != (row["duration_kind"] is None):
        errs.append(f"{where}: min_duration_s and duration_kind must both be set or both null")
    if row["min_duration_s"] is None and "duration" not in row["notes"].lower():
        errs.append(f"{where}: null duration needs a note that says why")
    if row["min_duration_s"] is not None and row["min_duration_s"] <= 0:
        errs.append(f"{where}: min_duration_s must be positive")
    # derived fields must agree with rate x duration and max_ber
    derivable = (row["rate_bps"] is not None and row["min_duration_s"] is not None
                 and row["max_ber"] is not None)
    if derivable:
        bits, e = max_errors(row["rate_bps"], row["min_duration_s"], row["max_ber"])
        if row["min_bits"] != bits:
            errs.append(f"{where}: min_bits {row['min_bits']} != {bits}")
        if row["max_errors_at_min_bits"] != e:
            errs.append(f"{where}: max_errors_at_min_bits {row['max_errors_at_min_bits']} != {e}")
    elif row["min_bits"] is not None or row["max_errors_at_min_bits"] is not None:
        errs.append(f"{where}: derived bit fields must be null when not derivable")
    ch = row["channel"]
    for k in CHANNEL_KEYS:
        if k not in ch:
            errs.append(f"{where}: channel missing '{k}'")
    if all(k in ch for k in CHANNEL_KEYS):
        n = ch["n_paths"]
        if not isinstance(n, int) or n < 1:
            errs.append(f"{where}: channel n_paths {n}")
        else:
            delays = ch["path_delays_ms"]
            if delays is None or len(delays) != n:
                errs.append(f"{where}: path_delays_ms must list {n} delays")
            if ch["fading"] and ch["fading_bw_hz_2sigma"] is None:
                errs.append(f"{where}: fading channel needs fading_bw_hz_2sigma")
            if not ch["fading"] and ch["fading_bw_hz_2sigma"] is not None:
                errs.append(f"{where}: non-fading channel must have fading_bw_hz_2sigma null")
    if not math.isfinite(row["snr_db"]):
        errs.append(f"{where}: snr_db not finite")
    check_source(row["source"], where, errs)
    if "procedure_source" in row:
        check_source(row["procedure_source"], f"{where} procedure_source", errs)
    for i, s in enumerate(row.get("corroborated_by", [])):
        check_source(s, f"{where} corroborated_by[{i}]", errs)


def check_file(path):
    errs = []
    edition = path.stem
    try:
        data = json.loads(path.read_text())
    except (OSError, ValueError) as exc:
        return [f"{path.name}: cannot read: {exc}"], 0
    if data.get("edition") != edition:
        errs.append(f"{path.name}: edition field {data.get('edition')!r}")
    rows = data.get("rows")
    if not isinstance(rows, list) or not rows:
        return errs + [f"{path.name}: no rows"], 0
    seen = set()
    for row in rows:
        if not isinstance(row, dict):
            errs.append(f"{path.name}: row is not an object")
            continue
        rid = row.get("id")
        if rid in seen:
            errs.append(f"{path.name}: duplicate id {rid}")
        seen.add(rid)
        check_row(row, edition, errs)
    return errs, len(rows)


def check_all(directory=HERE):
    """Return (errors, {edition: row count}); ids must be unique across editions too."""
    errors, counts, ids = [], {}, set()
    for ed in EDITIONS:
        path = Path(directory) / f"{ed}.json"
        errs, n = check_file(path)
        errors += errs
        counts[ed] = n
        if not errs:
            for r in json.loads(path.read_text())["rows"]:
                if r["id"] in ids:
                    errors.append(f"id {r['id']} used in more than one file")
                ids.add(r["id"])
    return errors, counts


def main():
    errors, counts = check_all()
    for e in errors:
        print("FAIL", e)
    print("rows:", ", ".join(f"{k}={v}" for k, v in counts.items()))
    print("PASS" if not errors else f"{len(errors)} error(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
