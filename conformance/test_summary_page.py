"""Tests of summary_page.py on synthetic records. They need a greybeard-pi-cluster checkout for its combine.py:

GREYBEARD_PI_CLUSTER=DIR python3 -IB conformance/test_summary_page.py
GREYBEARD_PI_CLUSTER=DIR python3 -IB conformance/test_summary_page.py --demo OUT     # sample page, marked synthetic
"""
import contextlib
import hashlib
import io
import json
import os
from pathlib import Path
import re
import shutil
import sys
import tempfile
import unittest
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import summary_page as S

JOB = "workloads/mars-suite/modem-110-full-x86-3"
PIN = "a" * 40                              # no real commit: synthetic pages cannot pass for a real one
SPLIT, SPLIT_FAIL = "110A-2400L-1fixed", "110A-2400L-2f-2ms-1hz"             # 9 segments, 86 errors allowed
MISSING, INVALID = "110A-4800Z-1fixed", "110A-4800Z-2f-2ms-0p5hz"           # 9 segments
WHOLE = "110D-D-static-3k-wid10L"
SYNC = "110D-D-wid10L-doppler-shift-p75"
LONG, POOR = "110D-D-wid0L-awgn", "110B-C-3200VL-poor"                      # the unbroken runs


def make_cluster(source, target):
    """The checkout's rule and job, with the job pinned to the synthetic commit."""
    for folder in (S.RULE, JOB):
        shutil.copytree(Path(source) / folder, target / folder, ignore=shutil.ignore_patterns("__pycache__"))
    (target / JOB / "modem_commit.txt").write_text(PIN + "\n")
    S.load_rule(target)
    import test_verify_full
    return test_verify_full


def record(row, seed, errors=0, stream=False):
    """The cluster repo's own synthetic record, for this job's limits and the synthetic commit."""
    MAKER.V.HERE = CLUSTER / JOB
    rec = MAKER.record(row, k=max(seed - 100, 0), errors=errors, stream=stream)
    rec["modem"]["commit"] = PIN
    rec["received_sha256"] = hashlib.sha256(f"{row} {stream} {seed} {errors}".encode()).hexdigest()
    rec["run_time"]["host_type"]["node"] = "PRIVATE-HOST"
    rec["modem"]["rx_command"][0] = "/home/PRIVATE/" + rec["modem"]["rx_command"][0].split("/")[-1]
    return rec


def campaign():
    """{(row, path, seed): record}: every task of the job, without errors."""
    limits = S.load_rule(CLUSTER).L.read_limits
    return {(t["row"], t["rx_path"], int(t["seed"])): record(t["row"], int(t["seed"]), stream=t["rx_path"] == "stream")
            for t in limits(CLUSTER / JOB / "limits.tsv").values()}


def write(folder, records, zips=False):
    for i, rec in enumerate(records):
        text = json.dumps(rec)
        if zips:
            with zipfile.ZipFile(folder / f"{i:04}.zip", "w") as z:
                z.writestr("attempt/records/r.json", text)
        else:
            (folder / f"{i:04}.json").write_text(text)


def entry(mode, us):
    return dict(mode=mode, commit=PIN, air_us=us, passed_us=us//2, runs=2,
                hours=us/S.HOUR, required_hours=1, airtime_met=us >= S.HOUR)


def mixed_campaign():
    """One of every case the page must show."""
    recs = campaign()
    recs[SPLIT, "file", 101] = record(SPLIT, 101, errors=86)                 # over a segment's own limit, not the sum's
    for seed in (101, 109):
        recs[SPLIT_FAIL, "file", seed] = record(SPLIT_FAIL, seed, errors=50)
    del recs[MISSING, "file", 104]
    recs[INVALID, "stream", 102]["bits_sent"] += 8
    recs[LONG, "file", 1] = record(LONG, 1, errors=432)
    return recs


class Page(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def build(self, records, entries=None, zips=False, extra=()):
        folder = Path(tempfile.mkdtemp(dir=self.root))
        write(folder, records, zips)
        for name, data in extra:
            (folder / name).write_bytes(data)
        page, listing, self.results, self.refused = S.build(CLUSTER, JOB, [folder], entries, synthetic=True)
        return page, listing

    def cells(self, page, row):
        """[result, errors, segments] of the file and of the stream path, links and bold removed."""
        line = next(x for x in page.split("## Lines")[1].splitlines() if x.startswith(f"| {row} |"))
        cells = [re.sub(r"\*\*|\[|\]\([^)]*\)", "", c) for c in line.strip("| ").split(" | ")]
        return cells[1:4], cells[4:7]

    def unbroken(self, page, row):
        part = page.split("## Unbroken")[1].split("## Lines")[0]
        return next(x for x in part.splitlines() if x.startswith(f"| {row} |"))

    def test_every_case_on_one_page(self):
        page, listing = self.build(mixed_campaign().values())
        self.assertEqual(self.cells(page, SPLIT), (["pass", "86 / 86", "9"], ["pass", "0 / 86", "9"]))
        self.assertEqual(self.cells(page, SPLIT_FAIL)[0], ["FAIL", "100 / 86", "9"])
        self.assertEqual(self.cells(page, MISSING), (["INCOMPLETE", "-", "8 of 9"], ["pass", "0 / 17280", "9"]))
        self.assertEqual(self.cells(page, INVALID)[1], ["INVALID", "-", "8 of 9, 1 refused"])
        self.assertEqual(self.cells(page, WHOLE)[0][::2], ["pass", "whole"])
        self.assertEqual(self.cells(page, SYNC)[0], ["pass", "0 / sync", "whole"])
        self.assertIn("file and stream: 179 pass, 1 fail, 1 incomplete, 1 invalid", page)
        self.assertIn("**Refused inputs: 1 (1 counted against a line, 0 belonging to no line)**", page)
        self.assertIn("not one unbroken transmission", page)
        self.assertIn("MIL-STD-188-110D C.6.1", page)
        self.assertIn("No accepted record for seed 104.", listing)
        self.assertIn(S.SYNTHETIC, page)
        self.assertIn(S.SYNTHETIC, listing)

    def test_unbroken_runs_are_apart(self):
        page, _ = self.build(mixed_campaign().values())
        self.assertIn("**[FAIL]", self.unbroken(page, LONG))
        self.assertIn("| 432 / ", self.unbroken(page, LONG))
        self.assertIn("[pass]", self.unbroken(page, POOR))
        self.assertIn("full-length runs: 1 pass, 1 fail, 0 incomplete, 0 invalid", page)
        self.assertEqual(self.cells(page, LONG)[0][0::2], ["pass", "3"])
        self.assertTrue(self.cells(page, LONG)[0][1].startswith("0 / "))
        recs = campaign()
        del recs[LONG, "file", 1]
        self.assertIn("**[INCOMPLETE]", self.unbroken(self.build(recs.values())[0], LONG))

    def test_verdicts_and_numbers_are_combine_py_s(self):
        page, _ = self.build(mixed_campaign().values())
        for r in self.results:
            if r["unbroken"]:
                continue
            verdict, errors, _ = self.cells(page, r["row"])[r["path"] == "stream"]
            self.assertEqual(verdict.lower(), r["verdict"])
            if r["bits"] is not None and r["max_errors"] is not None:
                self.assertEqual(errors, f"{r['errors']} / {r['max_errors']}")

    def test_segment_list(self):
        recs = mixed_campaign()
        page, listing = self.build(recs.values())
        rows = [x.strip("| ").split(" | ") for x in listing.splitlines() if x.startswith("| 110")]
        self.assertEqual(len(rows), len(recs) - 1)                          # all but the refused record
        for row, path, seed, bits, errors, acquired, eom, sha in rows:
            rec = recs[row, path, int(seed)]
            self.assertEqual((int(bits), int(errors), sha), (rec["bits_sent"], rec["bit_errors"], f"`{rec['received_sha256']}`"))
            self.assertEqual((acquired, eom), ("yes", "yes"))
        anchors = [x[4:].lower().replace(" ", "-") for x in listing.splitlines() if x.startswith("### ")]
        links = re.findall(r"\(segments\.md#([^)]*)\)", page)
        self.assertEqual(len(set(anchors)), 184)
        self.assertEqual(sorted(links), sorted(anchors))

    def test_nothing_private(self):
        junk = [("PRIVATE.zip", b"no zip"), ("PRIVATE.json", b'{"row_id": "PRIVATE", "rx_path": "PRIVATE"}')]
        page, listing = self.build(mixed_campaign().values(), extra=junk)
        for text in (page, listing):
            for word in ("PRIVATE", "/home/", str(self.root), str(CLUSTER)):
                self.assertNotIn(word, text)
        self.assertEqual(len(self.refused), 2)
        self.assertIn("**Refused inputs: 3 (1 counted against a line, 2 belonging to no line)**", page)

    def test_accepted_hash_with_duplicates(self):
        good = record(SPLIT, 101)
        page, listing = self.build([good, good])                            # identical: counted once
        self.assertEqual(self.cells(page, SPLIT)[0], ["INCOMPLETE", "-", "1 of 9"])
        other = dict(good, received_sha256="c" * 64)
        page, listing = self.build([good, other])
        self.assertEqual(self.cells(page, SPLIT)[0], ["INVALID", "-", "1 of 9, 1 refused"])
        self.assertIn(good["received_sha256"], listing)
        self.assertNotIn("c" * 64, listing)

    def test_flagged_segment(self):
        recs = campaign()
        recs[SPLIT, "file", 103]["receiver"]["eom"] = False
        page, listing = self.build(recs.values())
        self.assertEqual(self.cells(page, SPLIT)[0], ["pass", "0 / 86", "9, 1 flagged"])
        self.assertIn(f"| {SPLIT} | file | 103 | 960000 | 0 | yes | **NO** |", listing)

    def test_mixed_commits(self):
        for commits in ((PIN, "b" * 40), ("b" * 40, "b" * 40)):             # two commits, or one that is not the job's
            recs = [record(SPLIT, 101), record(SPLIT, 102)]
            for rec, commit in zip(recs, commits):
                rec["modem"]["commit"] = commit
            with self.assertRaisesRegex(ValueError, "mixed"):
                self.build(recs)
        with self.assertRaisesRegex(ValueError, "mixed"):
            self.build([record(SPLIT, 101)], [dict(entry("2400L", 1), commit="b" * 40)])

    def test_same_bytes(self):
        recs = list(mixed_campaign().values())
        self.assertEqual(self.build(recs), self.build(recs[::-1], zips=True))

    def test_no_hours_file(self):
        page, _ = self.build([record(SPLIT, 101)])
        stage = page.split("## Stage 8 airtime")[1]
        self.assertIn("**Not started.**", stage)
        modes = [x for x in stage.splitlines() if x.endswith(" |") and "/ 1" in x]
        self.assertEqual(len(modes), len(set(S.catalog()[0].values())))
        self.assertTrue(all(x.endswith("| 0.0000 / 1 | not started |") for x in modes))

    def test_hours(self):
        one = [record(SPLIT, 101)]
        page, _ = self.build(one, [entry("4800Z", S.HOUR), entry("600S", S.HOUR), entry("2400L", S.HOUR - 1)])
        for text in ("| 4800S | 1.0000 / 1 | met", "| 600S | 1.0000 / 1 | met", "| 2400L | 1.0000 / 1 | pending",
                     "| C3200VL | 0.0000 / 1 | no log"):
            self.assertIn(text, page)
        item = entry("2400L", S.HOUR - 1)
        for invalid in ([item, item], [dict(item, airtime_met=True)], [dict(item, mode="PRIVATE")],
                        [entry("4800Z", 1), entry("4800S", 1)]):
            with self.assertRaises(ValueError):
                self.build(one, invalid)

    def test_gaps(self):
        page, _ = self.build([record(SPLIT, 101)])
        self.assertEqual([page.count(f"| [#{n}]") for n in (18, 19, 20)], [2, 15, 8])
        self.assertIn("Appendix D results cover 3 kHz only.", page)

    def test_command(self):
        def run(records, *more):
            folder, out = Path(tempfile.mkdtemp(dir=self.root)), Path(tempfile.mkdtemp(dir=self.root))
            write(folder, records)
            with contextlib.redirect_stdout(io.StringIO()) as said, contextlib.redirect_stderr(io.StringIO()):
                try:
                    code = S.main(["--cluster", str(CLUSTER), "--job", JOB, "--out", str(out), str(folder), *more])
                except SystemExit as exc:
                    code = exc.code
            return code, said.getvalue(), sorted(p.name for p in out.iterdir())
        both = ["segments.md", "summary.md"]
        code, said, files = run(campaign().values())
        self.assertEqual((code, files), (0, both))
        self.assertIn("lines: 182 pass, 0 fail, 0 incomplete, 0 invalid\nunbroken: 2 pass", said)
        self.assertEqual(run(mixed_campaign().values())[::2], (1, both))
        bad = record(SPLIT, 101)
        bad["modem"]["commit"] = "b" * 40
        self.assertEqual(run([record(SPLIT, 102), bad])[::2], (2, []))
        self.assertEqual(run([])[::2], (2, []))                             # an empty folder is a wrong path
        hours = self.root / "hours.json"
        hours.write_text("null")
        self.assertEqual(run([bad], "--hours", str(hours))[::2], (2, []))


if __name__ == "__main__":
    source = os.environ.get("GREYBEARD_PI_CLUSTER")
    if not source:
        sys.exit("set GREYBEARD_PI_CLUSTER to a greybeard-pi-cluster checkout")
    with tempfile.TemporaryDirectory() as tmp:
        CLUSTER = Path(tmp).resolve() / "cluster"
        MAKER = make_cluster(source, CLUSTER)
        if sys.argv[1:2] == ["--demo"] and len(sys.argv) == 3:
            folder, out = Path(tmp) / "records", Path(sys.argv[2])
            folder.mkdir()
            write(folder, mixed_campaign().values())
            page, listing, _, _ = S.build(CLUSTER, JOB, [folder], synthetic=True)
            out.mkdir(parents=True, exist_ok=True)
            (out / S.PAGE).write_text(page, encoding="utf-8")
            (out / S.SEGMENTS).write_text(listing, encoding="utf-8")
        else:
            unittest.main()
