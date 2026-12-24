"""Build the modem conformance page and its segment list from a cluster pass.

python3 -IB conformance/summary_page.py --cluster GREYBEARD_PI_CLUSTER \\
    --job workloads/mars-suite/modem-110-full-x86-3 [--hours hours.json] --out OUT RECEIPTS [RECEIPTS ...]

RECEIPTS are folders of accepted receipts (*.zip) or runner records (*.json). OUT gets summary.md and segments.md.
Every verdict, count and limit comes from combine.py in the cluster checkout; this file holds no pass rule.
Exit 0: every line has a verdict and no input is refused (a fail is a verdict). Exit 1: the page is written, but a
line is incomplete or invalid, or an input is refused. Exit 2: nothing is written (for example, mixed commits).
"""
import argparse
import json
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import runner_lib as R

HOUR = 3_600_000_000
ISSUES = "https://github.com/Alex-Pennington/mARScom-modem/issues/"
CLUSTER_URL = "https://github.com/Alex-Pennington/greybeard-pi-cluster/blob/main/"
RULE = "workloads/mars-suite/modem-110-full-x86"        # combine.py, limits.py and verify_full.py for every job
PAGE, SEGMENTS = "summary.md", "segments.md"
VERDICTS = ("pass", "fail", "incomplete", "invalid")
SYNTHETIC = "**SYNTHETIC DATA. Made by test_summary_page.py to show the layout. Not a measurement of any modem.**"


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


def load_rule(cluster):
    """combine.py of the greybeard-pi-cluster checkout. Every verdict, count and limit comes from it."""
    folder = (Path(cluster) / RULE).resolve()
    require((folder / "combine.py").is_file(), f"no {RULE}/combine.py in the cluster checkout")
    sys.path.insert(0, str(folder))
    import combine
    require(Path(combine.__file__).resolve() == folder / "combine.py", "another combine.py is already loaded")
    return combine


def check_commit(rule, folders, pin):
    """Refuse the whole input if any readable record names another commit than the job's."""
    count = 0
    for folder in folders:
        before = count
        for _, text in rule.records([folder]):
            count += 1
            try:
                commit = rule.V.load_record(text)["modem"]["commit"]
            except (rule.V.Reject, ValueError, KeyError, TypeError):
                continue                          # combine() refuses it and the page counts it
            require(commit == pin, "mixed modem commits: a record is not at the job's commit")
        require(count > before, "a receipts folder holds no *.zip or *.json")


def read_results(rule, job, folders):
    """combine()'s results, its refused inputs, and {(row, path, seed): received_sha256} of the records it accepted."""
    hashes, check = {}, rule.V.check_record

    def keep_hash(rec, row, path, seed, limits):
        out = check(rec, row, path, seed, limits)
        hashes.setdefault((row, path, seed), rec["received_sha256"])    # combine() keeps the first accepted record
        return out

    rule.V.check_record = keep_hash
    try:
        results, refused = rule.combine(folders, job)
    finally:
        rule.V.check_record = check
    return results, refused, hashes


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


def title(r):
    return f"{r['row']} {r['path']}" + (" unbroken" if r["unbroken"] else "")


def verdict(r):
    """The verdict, linked to the row's segment list. Anything but a pass is bold capitals."""
    link = f"{SEGMENTS}#{title(r).lower().replace(' ', '-')}"        # GitHub's anchor for the heading
    return f"[pass]({link})" if r["verdict"] == "pass" else f"**[{r['verdict'].upper()}]({link})**"


def errors(r):
    if r["bits"] is None:
        return "-"
    return f"{r['errors']} / {'sync' if r['max_errors'] is None else r['max_errors']}"


def segments(r):
    have, need = r["present"], r["required"]
    text = str(need) if r["segments"] else "whole"
    if have != need:
        text = f"{have} of {need}"
    if r["problems"]:
        text += f", {len(r['problems'])} refused"
    if r["flagged"]:
        text += f", {len(r['flagged'])} flagged"
    return text


def tally(group):
    return ", ".join(f"{sum(r['verdict'] == v for r in group)} {v}" for v in VERDICTS)


def yes(value):
    return "yes" if value else "**NO**"


def render_page(pin, results, refused, hours, synthetic=False):
    live, gaps = catalog()
    rows = {(r["row"], r["path"]): r for r in results if not r["unbroken"]}
    unbroken = [r for r in results if r["unbroken"]]
    require(set(rows) == {(rid, rx) for rid in live for rx in ("file", "stream")},
            "the job's rows are not this repository's runnable lines")
    in_rows = sum(len(r["problems"]) for r in results)
    total = in_rows + len(refused)
    count = f"Refused inputs: {total} ({in_rows} counted against a line, {len(refused)} belonging to no line)"
    lines = ["# Modem conformance", ""]
    if synthetic:
        lines += [SYNTHETIC, ""]
    lines += [f"Modem commit `{pin}`", "",
              f"{len(live)} runnable lines, {len(gaps)} gaps", "",
              f"- Line results, file and stream: {tally(rows.values())}",
              f"- Unbroken full-length runs: {tally(unbroken)}",
              f"- **{count}**" if total else f"- {count}", "",
              "## How to read this page", "",
              "**A line with a number of segments is a sum of independent transmissions, not one unbroken transmission.** "
              "Each segment has its own data and channel seed. Their bits and errors are summed, and the line passes if "
              "the total errors are within the limit for the total bits. MIL-STD-188-110D C.6.1 fixes the time measured "
              "per condition: \"Each condition shall be measured for at least 60 minutes\" (AWGN), \"at least 5 hours\" "
              "(Poor). A line marked whole is one transmission.", "",
              "Errors are shown as errors / allowed errors. Sync lines use acquisition, EOM and exact length instead of an "
              "error limit. INCOMPLETE means a segment is missing. INVALID means a record was refused. Neither is a pass, "
              "and no error total is given. A flagged segment did not acquire or lost its EOM.", "",
              f"Each verdict links to its records in [{SEGMENTS}]({SEGMENTS}). The verdicts come from "
              f"[combine.py]({CLUSTER_URL}{RULE}/combine.py).", "",
              "## Unbroken full-length runs", "",
              "Each is one transmission of the full length. It is separate from the line's result below and is never "
              "summed into it.", "",
              "| Line | Path | Result | Errors / allowed | Bits | Acquired | EOM |", "|---|---|---|---|---:|---|---|"]
    for r in unbroken:
        part = r["parts"][0] if r["parts"] else None
        lines.append(f"| {r['row']} | {r['path']} | {verdict(r)} | {errors(r)} | {r['bits'] or '-'} | "
                     + (f"{yes(part['acquired'])} | {yes(part['eom'])} |" if part else "- | - |"))
    lines += ["", "## Lines", "",
              "| Line | File | Errors / allowed | Segments | Stream | Errors / allowed | Segments |",
              "|---|---|---|---|---|---|---|"]
    for rid in live:
        cells = [f(rows[rid, rx]) for rx in ("file", "stream") for f in (verdict, errors, segments)]
        lines.append(f"| {rid} | {' | '.join(cells)} |")
    lines += ["", "## Gaps", "", "Appendix D results cover 3 kHz only. "
              f"Wider settings remain open under [#19]({ISSUES}19).", "",
              "| Line | Issue |", "|---|---|"]
    for rid, issue in gaps.items():
        lines.append(f"| {rid} | [#{issue}]({ISSUES}{issue}) |")
    lines += ["", "## Stage 8 airtime", ""]
    if hours is None:
        lines += ["**Not started.** No on-air hours are logged.", ""]
    lines += ["Airtime includes failed rounds. "
              "The one-hour project target uses unrounded totals. 4800Z is shown as 4800S.", "",
              "| Mode | Hours / target | Status |", "|---|---:|---|"]
    for mode in sorted(set(live.values()) | set(hours or {})):
        us = (hours or {}).get(mode, 0)
        status = ("not started" if hours is None else "met" if us >= HOUR
                  else "pending" if mode in hours else "no log")
        lines.append(f"| {mode} | {us/HOUR:.4f} / 1 | {status} |")
    return "\n".join(lines) + "\n"


def render_segments(pin, results, hashes, synthetic=False):
    lines = ["# Modem conformance: every segment", ""]
    if synthetic:
        lines += [SYNTHETIC, ""]
    lines += [f"Modem commit `{pin}`", "",
              f"The accepted records behind [{PAGE}]({PAGE}). The seed is both the data seed and the channel seed. "
              "`received_sha256` is the hash of the received data."]
    for r in results:
        lines += ["", f"### {title(r)}", "", f"Result: {r['verdict']}. Records: {r['present']} of {r['required']}."]
        if r["missing"]:
            lines.append(f"No accepted record for seed {', '.join(map(str, r['missing']))}.")
        if r["problems"]:
            lines.append(f"Refused records: {len(r['problems'])}.")
        if r["parts"]:
            lines += ["", "| Row | Path | Seed | Bits | Errors | Acquired | EOM | received_sha256 |",
                      "|---|---|---:|---:|---:|---|---|---|"]
        for p in r["parts"]:
            lines.append(f"| {r['row']} | {r['path']} | {p['seed']} | {p['bits']} | {p['errors']} | {yes(p['acquired'])} | "
                         f"{yes(p['eom'])} | `{hashes[r['row'], r['path'], p['seed']]}` |")
    return "\n".join(lines) + "\n"


def build(cluster, job, folders, entries=None, synthetic=False):
    """-> (page, segment list, results, refused). entries is the station hours list, or None without a file."""
    cluster = Path(cluster).resolve()
    job = (cluster / job).resolve()
    require(cluster in job.parents and (job / "limits.tsv").is_file(), "the job is not a job folder in the cluster checkout")
    rule = load_rule(cluster)
    pin = rule.L.commit(job)
    require(re.fullmatch("[0-9a-f]{40}", pin), "invalid commit in the job folder")
    check_commit(rule, folders, pin)
    hours = None if entries is None else read_hours(entries, pin)
    results, refused, hashes = read_results(rule, job, folders)
    return (render_page(pin, results, refused, hours, synthetic),
            render_segments(pin, results, hashes, synthetic), results, refused)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--cluster", type=Path, required=True, help="greybeard-pi-cluster checkout")
    parser.add_argument("--job", type=Path, required=True, help="job folder, relative to the checkout")
    parser.add_argument("--hours", type=Path, help="stage 8 station hours (JSON); without it stage 8 is not started")
    parser.add_argument("--out", type=Path, required=True, help=f"folder for {PAGE} and {SEGMENTS}")
    parser.add_argument("receipts", type=Path, nargs="+", help="folder of receipts (*.zip) or records (*.json)")
    args = parser.parse_args(argv)
    try:
        entries = json.loads(args.hours.read_text(encoding="utf-8")) if args.hours else None
        require(args.hours is None or entries is not None, "expected station hours list")
        page, listing, results, refused = build(args.cluster, args.job, args.receipts, entries)
    except (KeyError, TypeError, AttributeError, OSError, ValueError, OverflowError) as exc:
        parser.error(str(exc) if type(exc) is ValueError else f"invalid input ({type(exc).__name__}: {exc})")
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / PAGE).write_text(page, encoding="utf-8", newline="\n")
    (args.out / SEGMENTS).write_text(listing, encoding="utf-8", newline="\n")
    # The reasons can hold local paths, so they go to stderr and never into the two files.
    for reason in [p for r in results for p in r["problems"]] + refused:
        print(f"refused {reason}", file=sys.stderr)
    print("lines:", tally([r for r in results if not r["unbroken"]]))
    print("unbroken:", tally([r for r in results if r["unbroken"]]))
    print("refused inputs:", len(refused) + sum(len(r["problems"]) for r in results))
    return 1 if refused or any(r["verdict"] in ("incomplete", "invalid") for r in results) else 0


if __name__ == "__main__":
    sys.exit(main())
