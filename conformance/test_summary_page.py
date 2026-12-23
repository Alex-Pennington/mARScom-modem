"""Run with python3 -IB conformance/test_summary_page.py. Add --demo for sample Markdown."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import summary_page as S

PIN = "a" * 40
ROWS = S.R.load_rows()


def entry(mode, us):
    return dict(mode=mode, commit=PIN, air_us=us, passed_us=us//2, runs=2,
                hours=us/S.HOUR, required_hours=1, airtime_met=us >= S.HOUR)


def fixture(folder, rid, stream=False, fail=False, seed=1):
    row = ROWS[rid]
    plan = S.R.plan_row(row)
    bits = S.B.expected_bits(row, plan)
    sync = row["kind"] == "sync"
    ber = row.get("max_ber")
    limit = S.R.pass_line_errors(ber, bits)
    rec = dict(schema=S.R.SCHEMA, record_class="conformance", conformance=True,
               row_id=rid, edition=row["edition"], table=row["table"], kind=row["kind"],
               rate_bps=plan["rate_bps"], interleaver=row["interleaver"],
               modem=dict(commit=PIN, tree_dirty=False), simulator=dict(name="m110d_chan"),
               seeds=dict(data=seed, channel=1), bits_sent=bits, data=dict(bits=bits),
               duration=dict(full_length=True), pass_line=dict(max_ber=ber, max_errors=limit),
               receiver=dict(acquired=True, eom=not fail), alignment=dict(missing_bits=0, extra_bits=0),
               bit_errors=limit+1 if fail and not sync else 0, result="fail" if fail else "pass",
               run_status="complete", call="PRIVATE", frequency=12345678)
    if stream:
        rec["rx_path"] = "stream"
    path = folder / f"{rid}__conformance__d{seed}c1{'__stream' if stream else ''}.json"
    path.write_text(json.dumps(rec))
    return path


def demo(folder):
    live, _ = S.catalog()
    for rid in live:
        fixture(folder, rid)
        fixture(folder, rid, stream=True, fail=rid == next(iter(live)))
    return S.render(folder, [entry("2400L", S.HOUR), entry("D2L", S.HOUR//2)])


class Page(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        self.rid = next(iter(S.catalog()[0]))

    def test_campaign(self):
        page = demo(self.folder)
        self.assertIn("182 of 182", page)
        self.assertEqual(page.count(".json)"), 182)
        self.assertEqual(page.count("__stream.json)"), 91)
        self.assertEqual(page.count("[fail]"), 1)
        self.assertIn("2400L | 1.0000 / 1 | met", page)
        self.assertIn("D2L | 0.5000 / 1 | pending", page)
        self.assertIn("C3200VL | 0.0000 / 1 | no log", page)
        self.assertIn(PIN, page)
        self.assertNotIn("PRIVATE", page)
        self.assertNotIn("12345678", page)
        self.assertEqual([page.count(f"| [#{n}]") for n in (18,19,20)], [2,15,8])

    def test_mixed_commits(self):
        fixture(self.folder, self.rid)
        path = fixture(self.folder, self.rid, stream=True)
        path.write_text(path.read_text().replace(PIN, "b"*40))
        with self.assertRaisesRegex(ValueError, "mixed"):
            S.render(self.folder, [])
        path.unlink()
        with self.assertRaisesRegex(ValueError, "mixed"):
            S.render(self.folder, [dict(entry("2400L", 1), commit="b"*40)])

    def test_missing_sync_and_duplicate(self):
        rid = next(k for k,v in ROWS.items() if v["kind"] == "sync")
        fixture(self.folder, rid, fail=True)
        self.assertIn("0 / sync · no | missing", S.render(self.folder, []))
        fixture(self.folder, rid, seed=2)
        with self.assertRaisesRegex(ValueError, "duplicate"):
            S.render(self.folder, [])

    def test_reject_nonfinal_wrong_path_and_false_result(self):
        path = fixture(self.folder, self.rid)
        original = json.loads(path.read_text())
        for change in (dict(record_class="short-run"), dict(rx_path="stream"),
                       dict(result="fail"), dict(bit_errors=-1), dict(run_status="incomplete")):
            path.write_text(json.dumps(dict(original, **change)))
            with self.subTest(change=change), self.assertRaises(ValueError):
                S.render(self.folder, [])

    def test_station_mode_names(self):
        fixture(self.folder, self.rid)
        log = [entry("4800Z", S.HOUR), entry("600S", S.HOUR)]
        page = S.render(self.folder, log)
        for mode in ("4800S", "600S"):
            self.assertIn(f"| {mode} | 1.0000 / 1 | met", page)
        with self.assertRaises(ValueError):
            S.render(self.folder, log + [entry("4800S", S.HOUR)])

    def test_hours(self):
        fixture(self.folder, self.rid)
        item = entry("2400L", S.HOUR-1)
        self.assertIn("pending", S.render(self.folder, [item]))
        for invalid in ([item, item], [dict(item, airtime_met=True)], [dict(item, mode="PRIVATE")]):
            with self.assertRaises(ValueError):
                S.render(self.folder, invalid)


if __name__ == "__main__":
    if sys.argv[1:] == ["--demo"]:
        with tempfile.TemporaryDirectory() as tmp:
            print(demo(Path(tmp)), end="")
    else:
        unittest.main()
