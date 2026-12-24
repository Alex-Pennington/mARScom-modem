"""Tests of summary_page.py on synthetic records. They need a greybeard-pi-cluster checkout for its combine.py:

GREYBEARD_PI_CLUSTER=DIR python3 -IB conformance/test_summary_page.py
GREYBEARD_PI_CLUSTER=DIR python3 -IB conformance/test_summary_page.py --demo OUT     # sample page, marked synthetic
"""
import contextlib
import datetime
import hashlib
import io
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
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


def hour(root, mode, n=1, how="transmit", commit=PIN, data_s=3600.0, sent=True, closed=True, log=""):
    """A folder as greybeard-radioberry tools/hours_run.py leaves it, with private values wherever it could hold them."""
    folder = root / f"hours-20270102T030405_{n:06}-{mode}"
    folder.mkdir(parents=True)
    (folder / "hour.json").write_text(json.dumps(dict(
        how=how, schema="hour/1", mode=mode, modem_commit=commit, data_s=data_s, pattern="PRIVATE",
        tx_freq_hz=7123456, host="PRIVATE-HOST", path="/home/PRIVATE", antenna="PRIVATE-ANT", serial="PRIVATE-SN")))
    if sent:
        (folder / "sent.jsonl").write_text(json.dumps(dict(
            start="2027-01-02T03:04:05+00:00", length_s=3601.0, receiver="PRIVATE", freq_hz=7123456)) + "\n")
    else:
        (folder / "not-counted.jsonl").write_text('{"why": "PRIVATE underrun at 7123456 Hz"}\n')
    if closed:
        (folder / "rx-1-run.json").write_text('{"device_serial": "PRIVATE-SN"}')
    (folder / "recorder.log").write_text("rx_record: PRIVATE-HOST /home/PRIVATE 7123456 Hz\n" + log)
    return folder


def gap(seconds, size="480"):
    """A line of recorder.log about a gap this long after the start of hour()'s transmission."""
    at = datetime.datetime(2027, 1, 2, 3, 4, 5, tzinfo=datetime.timezone.utc) + datetime.timedelta(seconds=seconds)
    return f"rx_record: GAP at sample 5, {at.isoformat()}: {size}, PRIVATE\n"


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

    def build(self, records, hours=None, zips=False, extra=()):
        folder = Path(tempfile.mkdtemp(dir=self.root))
        write(folder, records, zips)
        for name, data in extra:
            (folder / name).write_bytes(data)
        page, listing, self.results, self.refused, self.bad_hours = S.build(CLUSTER, JOB, [folder], hours, synthetic=True)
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

    def test_same_bytes(self):
        recs = list(mixed_campaign().values())
        self.assertEqual(self.build(recs), self.build(recs[::-1], zips=True))

    def table(self, root):
        """{mode: [state, data, date]} of the section made from these folders."""
        page = "\n".join(S.render_hours(PIN, S.read_hours(root)))
        return page, self.rows(page)

    def rows(self, page):
        part = page.split("## Stage 8 on-air hours")[1].split("|---|---|---:|---|")[1]
        return {c[0]: c[1:] for c in (x.strip("| ").split(" | ") for x in part.strip().splitlines())}

    def test_no_hours_folder(self):
        page, _ = self.build([record(SPLIT, 101)])
        self.assertIn("**Not started.**", page.split("## Stage 8 on-air hours")[1])
        rows = self.rows(page)
        self.assertEqual(len(rows), 99)
        self.assertEqual([list(rows)[i] for i in (0, 1, 12, 13, 43, 44, 47, 98)],
                         ["75S", "75L", "4800S", "C3200US", "C12800US", "D0S", "D1U", "D13L"])
        self.assertTrue(all(x == ["not started", "-", "-"] for x in rows.values()))
        self.assertEqual(self.bad_hours, [])

    def test_whole_broken_and_rehearsed(self):
        root = self.root / "hours"
        hour(root, "75S")
        hour(root, "75L", 1, sent=False)                                    # underrun, then sent again
        hour(root, "75L", 2)
        for n in (1, 2, 3):
            hour(root, "150S", n, sent=False)
        hour(root, "150L", how="rehearse")
        hour(root, "300S", log=gap(1800))                                   # sent, but the recording has a gap
        hour(root, "300L", closed=False)
        hour(root, "600S", data_s=20.0)
        (hour(root, "600L") / "recorder.log").unlink()
        page, rows = self.table(root)
        whole = ["sent whole", "3600", "2027-01-02"]
        self.assertEqual((rows["75S"], rows["75L"]), (whole, whole))
        self.assertEqual(rows["150S"], ["not counted (3 tries)", "-", "-"])
        self.assertEqual(rows["150L"], ["not started", "-", "-"])
        for mode in ("300S", "300L", "600S", "600L"):
            self.assertEqual(rows[mode][0], "not counted (1 try)", mode)
        self.assertIn("Sent whole with this source: 2 of 99 modes.", page)

    def test_how_near_a_gap_may_be(self):
        cases = [(3601.6, "32", True), (-0.9, "31", True), (-0.9, "38400", False), (-0.1, "32", False), (3601.1, "32", False),
                 (1800, "unknown length", False), (3601.6, "unknown length", True)]
        for i, (seconds, size, counts) in enumerate(cases):
            with self.subTest(seconds=seconds, size=size):
                root = self.root / str(i)
                hour(root, "75S", log=gap(seconds, size))
                self.assertEqual(self.table(root)[1]["75S"][0] == "sent whole", counts)
        root = self.root / "untimed"
        hour(root, "75S", log="rx_record: GAP at sample 5: 32, lost\n")    # no time: it may be anywhere
        self.assertEqual(self.table(root)[1]["75S"][0], "not counted (1 try)")

    def test_another_commit(self):
        root = self.root / "hours"
        hour(root, "75S", commit="b" * 40)
        hour(root, "75L", 1)
        hour(root, "75L", 2, commit="b" * 40)
        page, _ = self.build([record(SPLIT, 101)], root)
        rows = self.rows(page)
        self.assertEqual(rows["75S"][0], f"**NOT COUNTED: sent whole at another commit, source not compared** `{'b' * 40}`")
        self.assertEqual(rows["75L"][0], "sent whole")
        self.assertIn("Sent whole with this source: 1 of 99 modes.", page)
        self.assertEqual(self.bad_hours, ["75S: a whole hour that does not count for its commit"])
        with mock.patch.object(S, "tree", lambda repo, commit: "one tree"):
            self.build([record(SPLIT, 101)], root)
        self.assertEqual(self.bad_hours, [])

    def repository(self):
        """A throwaway git repository -> (its folder, a commit, one with the same tree, one with another tree)."""
        repo = self.root / "repo"
        repo.mkdir()

        def git(*args):
            return subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@invalid", "-c",
                                   "commit.gpgsign=false", *args], check=True, capture_output=True, text=True).stdout.strip()

        def commit(text):
            (repo / "source").write_text(text)
            git("add", "source")
            git("commit", "-q", "--allow-empty", "-m", "c")
            return git("rev-parse", "HEAD")

        git("init", "-q")
        return repo, commit("one"), commit("one"), commit("two")

    def test_same_source(self):
        repo, pin, same, other = self.repository()
        self.assertEqual(len({pin, same, other}), 3)
        root = self.root / "hours"
        for mode, commit in (("75S", pin), ("75L", same), ("150S", other), ("150L", "b" * 40)):
            hour(root, mode, commit=commit)
        with mock.patch.object(S, "HERE", repo):
            page = "\n".join(S.render_hours(pin, S.read_hours(root)))
        rows = self.rows(page)
        self.assertEqual(rows["75S"][0], "sent whole")
        self.assertEqual(rows["75L"], [f"sent whole, same source at commit `{same[:7]}`", "3600", "2027-01-02"])
        self.assertEqual(rows["150S"][0], f"**NOT COUNTED: sent whole at another commit** `{other}`")
        self.assertEqual(rows["150L"][0], f"**NOT COUNTED: sent whole at another commit, source not compared** `{'b' * 40}`")
        self.assertIn("Sent whole with this source: 2 of 99 modes.", page)
        self.assertIn("the same source tree", page)
        S.tree.cache_clear()
        with mock.patch.object(S, "HERE", repo), mock.patch.dict(os.environ, PATH=""):          # no git
            rows = self.rows("\n".join(S.render_hours(pin, S.read_hours(root))))
        S.tree.cache_clear()
        self.assertIn("source not compared", rows["75L"][0])
        self.assertEqual(rows["75S"][0], "sent whole")

    def test_underrun(self):
        """Exit code 6 of the player: hours_run.py writes not-counted.jsonl and no sent.jsonl; the recording is closed."""
        root = self.root / "hours"
        folder = hour(root, "75S", sent=False)
        (folder / "player.log").write_text("PRIVATE\n")
        (folder / "rb_play_1.json").write_text('{"exit_code": 6, "underruns": 1, "cutoff": "not needed"}')
        (folder / "75S.bin").write_bytes(b"data")
        self.assertFalse((folder / "sent.jsonl").exists())
        self.assertEqual(S.read_try(folder, "75S"), (PIN, 3600.0, None))
        self.assertEqual(self.table(root)[1]["75S"], ["not counted (1 try)", "-", "-"])

    def test_damaged_records(self):
        root = self.root / "hours"
        hour(root, "75S")
        (hour(root, "75L") / "hour.json").write_text('{"host": "PRIVATE')
        (hour(root, "150S") / "hour.json").unlink()
        (hour(root, "150L") / "sent.jsonl").write_text("PRIVATE\n")
        hour(root, "300S", commit="PRIVATE")
        hour(root, "300L", data_s="PRIVATE")
        hour(root, "600S", how="PRIVATE")
        (hour(root, "600L") / "hour.json").write_text("[]")
        hour(root, "PRIVATE")
        hour(root, "1200S", 1, sent=False)
        (hour(root, "1200S", 2) / "hour.json").write_text("")
        page, rows = self.table(root)
        self.assertEqual(rows["75S"][0], "sent whole")
        for mode in ("75L", "150S", "150L", "300S", "300L", "600S", "600L"):
            self.assertEqual(rows[mode], ["**damaged records: 1**", "-", "-"], mode)
        self.assertEqual(rows["1200S"][0], "not counted (1 try); **damaged records: 1**")
        self.assertIn("**Damaged records of no known mode: 1**", page)
        self.assertNotIn("PRIVATE", page)
        self.assertEqual(len(S.read_hours(root)[2]), 9)

    def test_nothing_private_from_hours(self):
        root = self.root / "hours"
        hour(root, "75S")
        hour(root, "75L", sent=False, log=gap(5))
        hour(root, "150S", commit="b" * 40)
        page, _ = self.build([record(SPLIT, 101)], root)
        for word in ("PRIVATE", "7123456", "7.123", "/home/", str(self.root), "hours-2027", "03:04"):
            self.assertNotIn(word, page)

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
        hours, good = self.root / "hours", campaign().values()
        hours.mkdir()
        for wrong in (hours, self.root / "nowhere"):                        # no hours-* folder; no folder
            self.assertEqual(run(good, "--hours", str(wrong))[::2], (2, []))
        hour(hours, "75S")
        self.assertEqual(run(good, "--hours", str(hours))[::2], (0, both))
        (hour(hours, "75L") / "hour.json").unlink()
        self.assertEqual(run(good, "--hours", str(hours))[::2], (1, both))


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
            page, listing, *_ = S.build(CLUSTER, JOB, [folder], synthetic=True)
            out.mkdir(parents=True, exist_ok=True)
            (out / S.PAGE).write_text(page, encoding="utf-8")
            (out / S.SEGMENTS).write_text(listing, encoding="utf-8")
        else:
            unittest.main()
