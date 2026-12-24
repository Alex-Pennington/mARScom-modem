"""Build the modem conformance page and its segment list from a cluster pass.

python3 -IB conformance/summary_page.py --cluster GREYBEARD_PI_CLUSTER \\
    --job workloads/mars-suite/modem-110-full-x86-3 [--hours DIR] --out OUT RECEIPTS [RECEIPTS ...]

RECEIPTS are folders of accepted receipts (*.zip) or runner records (*.json). OUT gets summary.md and segments.md.
--hours is the folder that holds the hours-UTC-MODE folders which greybeard-radioberry tools/hours_run.py wrote.
Every verdict, count and limit comes from combine.py in the cluster checkout; this file holds no pass rule.
Exit 0: every line has a verdict and no input is refused (a fail is a verdict). Exit 1: the page is written, but a
line is incomplete or invalid, an input is refused, or an hour is damaged or does not count for its commit. Exit 2:
nothing is written (for example, mixed commits in the receipts). An hour of another commit counts only if git in this
repository shows that both commits have the same source tree.
"""
import argparse
import collections
import datetime
import functools
import json
import math
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import runner_lib as R

HOUR_S = 3600
MARGIN_S = 0.2                  # hours_run.py: a gap this near to the transmission is inside it
FOLDER = re.compile(r"hours-\d{8}T\d{6}_\d{6}-(\w+)")
# The 99 payload modes, in the sender's order and with its names: MODES of greybeard-pi-cluster
# workloads/mars-suite/recording-decode/modes.py, from which greybeard-radioberry tools/bench_set.py makes the hours.
# tools/air.py has the same modes, but ends the Appendix D ultra-short names in US, not U.
MODES = ([f"{rate}{il}" for rate in (75, 150, 300, 600, 1200, 2400) for il in "SL"] + ["4800S"]
         + [f"C{rate}{il}" for rate in (3200, 4800, 6400, 8000, 9600) for il in ("US", "VS", "S", "M", "L", "VL")]
         + ["C12800US"] + [f"D{wid}{il}" for wid in range(14) for il in "USML" if (wid, il) != (0, "U")])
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


def gap_inside(log, start, length_s):
    """hours_run.gap_inside: is a gap of recorder.log inside the transmission, or less than MARGIN_S from it?"""
    for text in log.read_text(encoding="utf-8", errors="replace").splitlines():
        if "GAP at sample" in text:
            m = re.search(r"GAP at sample \d+, (\S+): (\d+|unknown length),", text)
            if not m:
                return True
            at = datetime.datetime.fromisoformat(m[1]).timestamp()
            size = 0 if m[2].startswith("unknown") else int(m[2]) / 48000
            if at + size > start - MARGIN_S and at < start + length_s + MARGIN_S:
                return True
    return False


def read_try(folder, mode):
    """One transmission's folder -> (commit, seconds of data, UTC date of a whole hour or None). None for a rehearsal.

    Whole is what hours_run.whole() accepts (sent once, recording closed, no gap), with a recorder.log and 3,600 s of data.
    """
    row = json.loads((folder / "hour.json").read_text(encoding="utf-8"))
    if row["how"] == "rehearse":
        return None
    commit, data_s = row["modem_commit"], row["data_s"]
    require(row["how"] == "transmit" and row["schema"] == "hour/1" and row["mode"] == mode
            and re.fullmatch("[0-9a-f]{40}", commit) and type(data_s) in (int, float) and math.isfinite(data_s),
            "not a record of this test")
    path, log = folder / "sent.jsonl", folder / "recorder.log"
    sent = [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines()] if path.exists() else []
    if len(sent) != 1 or data_s < HOUR_S or not log.is_file() or not any(folder.glob("rx-*-run.json")):
        return commit, data_s, None
    began = datetime.datetime.fromisoformat(sent[0]["start"])
    require(began.tzinfo, "a start without a time zone")
    if gap_inside(log, began.timestamp(), sent[0]["length_s"]):
        return commit, data_s, None
    return commit, data_s, began.astimezone(datetime.timezone.utc).date()


def read_hours(folder):
    """-> ({mode: its transmissions}, {mode or None: damaged folders}, reasons). Rehearsals are in neither."""
    found = [(p, m[1]) for p in sorted(folder.iterdir()) if (m := FOLDER.fullmatch(p.name)) and p.is_dir()]
    require(found, "no hours-UTC-MODE folder in the hours folder")
    tries, damaged, reasons = {mode: [] for mode in MODES}, collections.Counter(), []
    for path, mode in found:
        try:
            require(mode in tries, "not one of the modes")
            if one := read_try(path, mode):
                tries[mode].append(one)
        except (OSError, ValueError, KeyError, TypeError, OverflowError) as exc:
            damaged[mode if mode in tries else None] += 1
            reasons.append(f"{path.name}: damaged record ({type(exc).__name__}: {exc})")
    return tries, damaged, reasons


@functools.lru_cache(maxsize=None)
def tree(repo, commit):
    """The source tree of a commit, or None without git, the repository or the commit."""
    try:
        done = subprocess.run(["git", "-C", str(repo), "rev-parse", "--verify", "--quiet", commit + "^{tree}"],
                              capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.SubprocessError):
        return None
    return done.stdout.strip() if done.returncode == 0 else None


def same_source(commit, pin):
    """True if the commit is the pin or has its source tree, False if not, None if git cannot compare them."""
    if commit == pin:
        return True
    trees = tree(HERE, commit), tree(HERE, pin)
    return None if None in trees else trees[0] == trees[1]


def render_hours(pin, hours):
    """The stage 8 section. hours is read_hours() of the records, or None without them."""
    tries, damaged, _ = hours or ({}, {}, [])
    rows, whole = [], 0
    for mode in MODES:
        mine = tries.get(mode, [])
        done = [t for t in mine if t[2]]
        counted = [t for t in done if same_source(t[0], pin)]
        state, data, date = "not started", "-", "-"
        if done:
            commit, data_s, date = (counted or done)[-1]
            data = f"{data_s:.0f}"
            if counted:
                state = "sent whole" if commit == pin else f"sent whole, same source at commit `{commit[:7]}`"
                whole += 1
            else:
                unknown = ", source not compared" if same_source(commit, pin) is None else ""
                state = f"**NOT COUNTED: sent whole at another commit{unknown}** `{commit}`"
        elif mine:
            state = f"not counted ({len(mine)} {'try' if len(mine) == 1 else 'tries'})"
        if damaged.get(mode):
            note = f"**damaged records: {damaged[mode]}**"
            state = note if state == "not started" else f"{state}; {note}"
        rows.append(f"| {mode} | {state} | {data} | {date} |")
    lines = ["## Stage 8 on-air hours", "",
             "**Not started.** No on-air hours are logged." if hours is None else
             f"**Sent whole with this source: {whole} of {len(MODES)} modes.**", ""]
    if damaged.get(None):
        lines += [f"**Damaged records of no known mode: {damaged[None]}**", ""]
    return lines + [
        "An hour is one unbroken transmission in one direction with 3,600 s of data in one mode, the 2047 test pattern. "
        "A sum of shorter transmissions does not count. It is on-air time, not a decode result: the recordings are not "
        "decoded for this page. The JITC test procedures for MIL-STD-188-110B, Subtest 10, Table 10.4, say: \"Send a 2047 "
        "test pattern from system A to system B (serial data) for 1 hour.\" STANAG 4539 Edition 1, Annex B, 4.6.3, says "
        "for the AWGN channel: \"Each condition shall be measured for at least 15 minutes for 1.0E-4 BER, and at least "
        "60 minutes for 1.0E-5 BER.\"", "",
        "A transmission is whole if it was sent without a break, its recording was closed, and the recording has no gap "
        f"inside it or less than {MARGIN_S} s from it. It counts if it was made at this modem commit, or at a commit that git "
        "shows to have the same source tree; its row then names that commit. A rehearsal never counts. A transmission that was stopped or still "
        "runs is not counted. The record does not say whether the signal went to an antenna or through a bench cable. "
        "4800S is the uncoded rate that the line tables call 4800Z.", "",
        "| Mode | State | Data (s) | UTC date |", "|---|---|---:|---|", *rows]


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
    lines += ["", *render_hours(pin, hours)]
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


def build(cluster, job, folders, hours_folder=None, synthetic=False):
    """-> (page, segment list, results, refused, reasons against hours). hours_folder holds the hours-* folders."""
    cluster = Path(cluster).resolve()
    job = (cluster / job).resolve()
    require(cluster in job.parents and (job / "limits.tsv").is_file(), "the job is not a job folder in the cluster checkout")
    rule = load_rule(cluster)
    pin = rule.L.commit(job)
    require(re.fullmatch("[0-9a-f]{40}", pin), "invalid commit in the job folder")
    check_commit(rule, folders, pin)
    hours = None if hours_folder is None else read_hours(Path(hours_folder))
    results, refused, hashes = read_results(rule, job, folders)
    bad_hours = [] if hours is None else hours[2] + [
        f"{mode}: a whole hour that does not count for its commit" for mode, tries in hours[0].items()
        if any(t[2] for t in tries) and not any(t[2] and same_source(t[0], pin) for t in tries)]
    return (render_page(pin, results, refused, hours, synthetic),
            render_segments(pin, results, hashes, synthetic), results, refused, bad_hours)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--cluster", type=Path, required=True, help="greybeard-pi-cluster checkout")
    parser.add_argument("--job", type=Path, required=True, help="job folder, relative to the checkout")
    parser.add_argument("--hours", type=Path, help="folder with the hours-* folders of the counted run; without it stage 8 is not started")
    parser.add_argument("--out", type=Path, required=True, help=f"folder for {PAGE} and {SEGMENTS}")
    parser.add_argument("receipts", type=Path, nargs="+", help="folder of receipts (*.zip) or records (*.json)")
    args = parser.parse_args(argv)
    try:
        page, listing, results, refused, bad_hours = build(args.cluster, args.job, args.receipts, args.hours)
    except (KeyError, TypeError, AttributeError, OSError, ValueError, OverflowError) as exc:
        parser.error(str(exc) if type(exc) is ValueError else f"invalid input ({type(exc).__name__}: {exc})")
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / PAGE).write_text(page, encoding="utf-8", newline="\n")
    (args.out / SEGMENTS).write_text(listing, encoding="utf-8", newline="\n")
    # The reasons can hold local paths, so they go to stderr and never into the two files.
    for reason in [p for r in results for p in r["problems"]] + refused + bad_hours:
        print(f"refused {reason}", file=sys.stderr)
    print("lines:", tally([r for r in results if not r["unbroken"]]))
    print("unbroken:", tally([r for r in results if r["unbroken"]]))
    print("refused inputs:", len(refused) + sum(len(r["problems"]) for r in results))
    return 1 if refused or bad_hours or any(r["verdict"] in ("incomplete", "invalid") for r in results) else 0


if __name__ == "__main__":
    sys.exit(main())
