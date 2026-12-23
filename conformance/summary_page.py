"""Build the M6 page beside a flat directory of final-pass records.

python3 -IB conformance/summary_page.py records/ hours.json > records/summary.md
Use a dedicated directory with only the canonical record JSON files. Keep the
station hours export outside it. Missing paths remain visible during collection.
"""
import argparse
import json
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import batch_lib as B

R = B.R
HOUR = 3_600_000_000
ISSUES = "https://github.com/Alex-Pennington/mARScom-modem/issues/"


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def catalog():
    live, gaps = {}, {}
    for rid, row in R.load_rows().items():
        try:
            plan = R.plan_row(row)
        except R.Gap:
            gaps[rid] = {"C": 18, "D": 19, "F": 20}[rid.split("-")[1]]
            continue
        # Station uses C3200VL and D2L where the simulator uses 3200VL and WID2L.
        mode = plan["mode"]
        if plan["family"] == "appc":
            mode = "C" + mode
        elif plan["family"] == "appd":
            mode = "D" + mode.removeprefix("WID")
        live[rid] = mode
    return live, gaps


def read_records(folder, live):
    results = {}
    commit = None
    for path in sorted(folder.glob("*.json")):
        require(path.is_file() and not path.is_symlink(), "expected regular records")
        rec = json.loads(path.read_text(encoding="utf-8"))
        rid, rx = rec["row_id"], rec.get("rx_path", "file")
        require(rid in live and rx in ("file", "stream"), "unknown row or path")
        require((rid, rx) not in results, f"duplicate {rid} {rx}")
        pin = rec["modem"]["commit"]
        require(re.fullmatch("[0-9a-f]{40}", pin), "invalid commit")
        require(commit in (None, pin), "mixed modem commits")
        commit = pin
        seeds = rec["seeds"]
        require(set(seeds) == {"data", "channel"} and
                all(type(n) is int and n >= 0 for n in seeds.values()), "invalid seeds")
        st = dict(modem_commit=pin, seeds=seeds)
        unit = rid + ("@stream" if rx == "stream" else "")
        require(path.name == B.record_name(unit, "conformance", st), f"name mismatch for {rid} {rx}")
        errors = rec["bit_errors"]
        receiver = rec["receiver"]
        require(type(errors) is int and errors >= 0 and type(receiver["acquired"]) is bool
                and type(receiver["eom"]) is bool and rec["conformance"] is True,
                f"invalid metrics for {rid} {rx}")
        require(not B.check_record(rec, {"row_id": unit}, st), f"invalid final record for {rid} {rx}")
        limit = rec["pass_line"].get("max_errors")
        target = "sync" if limit is None else str(int(limit))
        eom = "yes" if receiver["eom"] else "no"
        results[rid, rx] = f"[{rec['result']}]({path.name}) · {errors} / {target} · {eom}"
    require(commit, "no final records")
    return commit, results


# Extra logged modes may not have a runnable simulator row. Never render
# arbitrary input strings as mode labels. No station imports in the modem repo.
STATION_MODE = re.compile(
    r"(?:75|150|300|600|1200|2400)[SL]|4800S|C12800US|"
    r"C(?:3200|4800|6400|8000|9600)(?:US|VS|S|M|L|VL)|D(?:[0-9]|1[0-3])[USML]")


def read_hours(entries, commit):
    totals = {}
    require(isinstance(entries, list), "expected station hours list")
    for item in entries:
        require(item["commit"] == commit, "mixed modem commits in hours")
        mode, us = item["mode"], item["air_us"]
        # The uncoded table row uses Z. The station tool and plan use S.
        if mode == "4800Z":
            mode = "4800S"
        require(STATION_MODE.fullmatch(mode) and mode not in totals, "unexpected or duplicate station mode")
        require(type(us) is int and us >= 0 and item["required_hours"] == 1
                and item["hours"] == us / HOUR and item["airtime_met"] is (us >= HOUR),
                "inconsistent airtime")
        totals[mode] = us
    return totals


def render(folder, entries):
    live, gaps = catalog()
    commit, results = read_records(folder, live)
    hours = read_hours(entries, commit)
    modes = sorted(set(live.values()) | set(hours))
    lines = ["# Modem conformance", "", f"Modem commit `{commit}`", "",
             f"{len(results)} of {2*len(live)} records · {len(live)} runnable lines · {len(gaps)} gaps",
             "", "Each cell gives the result, errors / maximum errors and EOM. "
             "Sync rows use acquisition, EOM and exact length instead of an error limit.",
             "", "| Line | File | Stream |", "|---|---|---|"]
    for rid in live:
        file, stream = (results.get((rid, rx), "missing") for rx in ("file", "stream"))
        lines.append(f"| {rid} | {file} | {stream} |")
    lines += ["", "## Gaps", "", "Appendix D results cover 3 kHz only. "
              f"Wider settings remain open under [#19]({ISSUES}19).", "",
              "| Line | Issue |", "|---|---|"]
    for rid, issue in gaps.items():
        lines.append(f"| {rid} | [#{issue}]({ISSUES}{issue}) |")
    lines += ["", "## Stage 8 airtime", "", "Airtime includes failed rounds. "
              "The one-hour project target uses unrounded totals. 4800Z is shown as 4800S.", "", "| Mode | Hours / target | Status |", "|---|---:|---|"]
    for mode in modes:
        us = hours.get(mode, 0)
        status = "met" if us >= HOUR else "pending" if mode in hours else "no log"
        lines.append(f"| {mode} | {us/HOUR:.4f} / 1 | {status} |")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("records", type=Path)
    parser.add_argument("hours", type=Path)
    args = parser.parse_args()
    try:
        sys.stdout.write(render(args.records, json.loads(args.hours.read_text(encoding="utf-8"))))
    except (KeyError, TypeError, AttributeError, OSError, ValueError, OverflowError) as exc:
        parser.error(str(exc) if type(exc) is ValueError else "invalid record or hours input")
