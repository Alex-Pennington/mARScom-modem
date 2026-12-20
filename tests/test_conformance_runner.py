"""Conformance runner: pass-line maths, data patterns, bit counting and alignment, plans, exit codes,
and the record schema (plan Step 3). The end-to-end cases need a build (CONF_BUILD or ./build)
and skip without one."""
import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "conformance"))
import run_line
import run_table
import runner_lib as R

BUILD = Path(os.environ.get("CONF_BUILD") or ROOT / "build")
HAVE_BUILD = (BUILD / "bM/bin/m110a_rx").exists() and (BUILD / "dsp/appc_rx").exists()

# plan section 5: every field a record carries
SECTION5 = ("edition", "row_id", "rate_bps", "interleaver", "channel", "simulator", "modem", "seeds",
            "bits_sent", "bit_errors", "pass_line", "result", "run_time")


class PassLine(unittest.TestCase):
    def test_600l_reference_example(self):
        bits = 600 * 3600
        self.assertEqual(bits, 2160000)
        self.assertEqual(R.pass_line_errors(1.0e-5, bits), 21)       # 21.6 -> 21
        self.assertEqual(R.pass_line_errors(1.0e-3, 4800 * 3600), 17280)

    def test_exact_boundary(self):
        self.assertEqual(R.pass_line_errors(1e-5, 100000), 1)         # 1.0 exactly, no float round-down
        self.assertEqual(R.pass_line_errors(1e-5, 99999), 0)
        self.assertEqual(R.pass_line_errors(None, 10), None)

    def test_agrees_with_every_table_row(self):
        n = 0
        for row in R.load_rows().values():
            if row["min_bits"] and row["max_ber"]:
                self.assertEqual(R.pass_line_errors(row["max_ber"], row["min_bits"]),
                                 row["max_errors_at_min_bits"], row["id"])
                n += 1
        self.assertGreater(n, 40)

    def test_default_duration(self):
        rows = R.load_rows()
        self.assertEqual(R.default_duration_s(rows["110B-600L-2f-2ms-1hz"]), 3600)
        self.assertEqual(R.default_duration_s(rows["110A-600L-2f-2ms-1hz"]), 3600)   # plan default
        self.assertEqual(R.default_duration_s(rows["110B-C-9600VL-poor"]), 18000)


class Data(unittest.TestCase):
    def test_prbs2047(self):
        b = R.prbs2047_bits(2047 * 2)
        self.assertEqual(int(b[:2047].sum()), 1024)                   # maximal-length: 2^10 ones
        self.assertTrue((b[:2047] == b[2047:]).all())                 # period 2047
        self.assertEqual(b[:11].tolist(), [1] * 11)                   # all-ones register, output stage 11
        self.assertTrue((R.prbs2047_bits(100, 5) == b[5:105]).all())  # phase

    def test_seeded_and_deterministic(self):
        rows = R.load_rows()
        plain, jitc = rows["110A-600L-2f-2ms-1hz"], rows["110B-600L-2f-2ms-1hz"]
        a, pa = R.make_data(plain, 8000, 7)
        self.assertEqual(R.make_data(plain, 8000, 7)[0], a)
        self.assertNotEqual(R.make_data(plain, 8000, 8)[0], a)
        self.assertTrue(pa.startswith("prng"))
        j, pj = R.make_data(jitc, 8000, 1)
        self.assertTrue(pj.startswith("jitc-2047"))
        self.assertEqual(j, __import__("numpy").packbits(R.prbs2047_bits(8000, 1)).tobytes())

    def test_bad_bit_count(self):
        with self.assertRaises(R.RunError):
            R.make_data(R.load_rows()["110A-600L-2f-2ms-1hz"], 12, 1)


class Counting(unittest.TestCase):
    sent = bytes(range(256)) * 4

    def test_identical(self):
        r = R.count_errors(self.sent, self.sent)
        self.assertEqual((r["bit_errors"], r["bits_sent"], r["missing_bits"], r["extra_bits"]), (0, 8192, 0, 0))

    def test_flipped_bits(self):
        got = bytearray(self.sent)
        got[3] ^= 0b00000101      # 2 bits
        got[900] ^= 0xFF          # 8 bits
        self.assertEqual(R.count_errors(self.sent, bytes(got))["bit_errors"], 10)

    def test_missing_tail_counts_as_errors(self):
        r = R.count_errors(self.sent, self.sent[:-10])
        self.assertEqual((r["bit_errors"], r["missing_bits"]), (80, 80))

    def test_extra_bytes_count_as_errors(self):
        r = R.count_errors(self.sent, self.sent + b"\x00\x00")
        self.assertEqual((r["bit_errors"], r["extra_bits"]), (16, 16))

    def test_nothing_delivered(self):
        r = R.count_errors(self.sent, b"")
        self.assertEqual(r["bit_errors"], 8192)

    def test_slip_is_not_hidden(self):
        # one bit inserted at the start: positional alignment must report a failure, with a hint
        bits = __import__("numpy").unpackbits(__import__("numpy").frombuffer(self.sent, dtype="u1"))
        slipped = __import__("numpy").packbits(__import__("numpy").concatenate([[1], bits])).tobytes()[:len(self.sent)]
        r = R.count_errors(self.sent, slipped)
        self.assertGreater(r["bit_errors"], 3000)
        self.assertEqual(r["slip_hint"]["offset_bits"], 1)


class Plans(unittest.TestCase):
    rows = R.load_rows()

    def test_row_count(self):
        self.assertEqual(len(self.rows), 116)

    def test_paths(self):
        p = R.plan_row(self.rows["110B-2400L-1fixed"])
        self.assertEqual((p["tx"], p["rx"], p["mode"]), ("modem_tx_wav", "m110a_rx", "2400L"))
        self.assertEqual(R.plan_row(self.rows["110A-4800Z-1fixed"])["mode"], "4800S")
        p = R.plan_row(self.rows["110D-C-9600VL-poor"])
        self.assertEqual((p["tx"], p["mode"]), ("appc_tx", "9600VL"))
        p = R.plan_row(self.rows["110D-D-wid10L-poor"])
        self.assertEqual((p["wid"], p["rate_bps"]), (10, 9600))
        self.assertIn("48 kHz: m110d_tx and m110d_rx are 3 kHz only", p["partial_gaps"])

    def test_gaps(self):
        for rid in ("110D-F-9600VL-awgn", "110B-C-12800VL-awgn", "110D-D-static-6k-wid2L"):
            with self.assertRaises(R.Gap, msg=rid):
                R.plan_row(self.rows[rid])
        whole = [g for g in run_table.gap_list() if g["scope"] == "whole row"]
        self.assertEqual(len(whole), 25)

    def test_channel_args(self):
        a, d = R.channel_spec(self.rows["110B-600L-2f-2ms-1hz"], 7)
        self.assertEqual(a, ["--snr", "7", "--noise-bw", "3000", "--path", "0:0:1", "--path", "2:0:1"])
        a, _ = R.channel_spec(self.rows["110B-2400L-1fixed"], 10)
        self.assertEqual(a[-2:], ["--preset", "awgn"])
        a, _ = R.channel_spec(self.rows["110D-D-static-3k-wid10L"], 50)
        self.assertEqual(a[4:], ["--path", "0:0:0", "--path", "2:0:0", "--path", "4.5:0:0"])
        a, _ = R.channel_spec(self.rows["110B-C-9600VL-doppler-shift-m75"], 30)
        self.assertEqual(a[-2:], ["--foff", "-75"])
        a, _ = R.channel_spec(self.rows["110B-C-9600VL-doppler-sweep"], 24)
        self.assertEqual(a[-2:], ["--sweep", "75:3.5:-75"])


class ExitCodes(unittest.TestCase):
    def call(self, **eff):
        buf = io.StringIO()
        with redirect_stdout(buf), redirect_stderr(buf), mock.patch.object(R, "run_line", **eff):
            return run_line.main(["110B-600L-2f-2ms-1hz", "--out", tempfile.gettempdir()])

    rec = {"row_id": "x", "record_class": "conformance", "result": "pass", "bit_errors": 0, "bits_sent": 8,
           "pass_line": {"max_errors": 0}, "duration": {"signal_s": 1}, "run_time": {"compute_s": {}},
           "_path": "p"}

    def test_codes(self):
        self.assertEqual(self.call(return_value=(self.rec, R.EXIT_PASS)), 0)
        self.assertEqual(self.call(return_value=(dict(self.rec, result="fail"), R.EXIT_FAIL)), 1)
        self.assertEqual(self.call(side_effect=R.RunError("tool crashed")), 2)
        self.assertEqual(self.call(side_effect=R.Gap("no path")), 3)
        self.assertEqual(len({R.EXIT_PASS, R.EXIT_FAIL, R.EXIT_ERROR, R.EXIT_GAP}), 4)

    def test_real_gap_and_unknown_row(self):
        for rid, want in (("110D-F-9600VL-awgn", 3), ("no-such-row", 2)):
            buf = io.StringIO()
            with redirect_stderr(buf):
                self.assertEqual(run_line.main([rid, "--out", tempfile.gettempdir()]), want)

    def test_table_exit_is_the_gate(self):
        def fake(code):
            return lambda rid, args, extra: (rid, code, "line", "", 0.1)
        for codes, want in (([0, 0], 0), ([0, 1], 1), ([1, 2], 2), ([0, 3], 3), ([3, 1], 1)):
            seq = iter(codes)
            with tempfile.TemporaryDirectory() as d, mock.patch.object(run_table, "one", lambda *a: fake(next(seq))(*a)), \
                    mock.patch.object(R.Tools, "require", return_value=Path("x")), redirect_stdout(io.StringIO()):
                self.assertEqual(run_table.main(["--rows", "110A-75L-*,110A-150L-*", "--jobs", "1", "--out", d]), want)


class KnownBadSteps(unittest.TestCase):
    def test_default_steps_down_from_row(self):
        self.assertEqual(R.known_bad_steps(9, False), [-1, -11, -21])
        self.assertEqual(R.known_bad_steps(20, False), [10, 0, -10])

    def test_sync_and_strong_rows_start_at_floor(self):
        self.assertEqual(R.known_bad_steps(20, True), [-10, -20, -30])
        self.assertEqual(R.known_bad_steps(50, False), [-10, -20, -30])

    def test_explicit_offset_is_one_step(self):
        self.assertEqual(R.known_bad_steps(9, False, 4), [5])
        self.assertEqual(R.known_bad_steps(50, False, 10), [40])


class KnownBadRule(unittest.TestCase):
    """The stepped rule through run_line, with the channel and receiver mocked: results by SNR."""

    def run_with(self, fail_below, offset=None):
        def fake_rx(plan, tools, y, fs, work, nbits, timing):
            timing["rx_s"] = 0.0
            return b"", {"acquired": True, "eom": False, "success": False, "messages": 1, "mode_decoded": "x"}, []

        calls = []

        def fake_chan(row, snr):
            calls.append(snr)
            return ["--snr", str(snr)], {"model": "mock", "snr_db": snr}

        def fake_count(data, got):
            snr = calls[-1]
            errs = 0 if snr >= fail_below else 100
            return {"bits_sent": 8000, "bit_errors": errs, "method": "m", "delivered_bits": 8000,
                    "missing_bits": 0, "extra_bits": 0, "slip_hint": None}

        with tempfile.TemporaryDirectory() as d, \
                mock.patch.object(R, "channel_spec", fake_chan), mock.patch.object(R, "receive", fake_rx), \
                mock.patch.object(R, "count_errors", fake_count), \
                mock.patch.object(R, "transmit", lambda *a: (__import__("numpy").zeros(9600, "int16"), [])), \
                mock.patch.object(R, "run_m110d_chan", lambda t, c, s, i, o: (o.write_bytes(b"") and 0 or ["chan"], {})), \
                mock.patch.object(R, "read_wav", lambda p: (9600, __import__("numpy").zeros(9600, "int16"))), \
                mock.patch.object(R.wavfile, "write", lambda *a: None), \
                mock.patch.object(R, "build_flags", return_value={}), mock.patch.object(R.Tools, "require", return_value=Path("x")), \
                mock.patch.object(R, "chan_version", return_value="v"):
            rec, code = R.run_line("110A-2400L-2f-2ms-5hz", precheck="known-bad", out=d, work=d + "/w",
                                   scratch=d, build=d, snr_offset=offset, seconds=10)
        return rec, code, calls

    def test_stops_at_first_failing_step(self):
        rec, code, calls = self.run_with(fail_below=15)    # row SNR 30: passes at 10 dB under (20), fails at 20 dB under (10)
        pc = rec["precheck"]
        self.assertEqual(code, 0)
        self.assertTrue(pc["satisfied"])
        self.assertEqual(pc["offset_db"], 20)
        self.assertEqual([s["offset_db"] for s in pc["steps"]], [10, 20])
        self.assertEqual([s["result"] for s in pc["steps"]], ["pass", "fail"])
        self.assertEqual(len(calls), 2)

    def test_first_step_failing_runs_one_step(self):
        rec, code, calls = self.run_with(fail_below=100)
        self.assertEqual((code, rec["precheck"]["offset_db"], len(calls)), (0, 10, 1))

    def test_no_step_fails_is_unsatisfied(self):
        rec, code, calls = self.run_with(fail_below=-1000)
        pc = rec["precheck"]
        self.assertEqual(code, 1)
        self.assertFalse(pc["satisfied"])
        self.assertEqual(len(pc["steps"]), 3)
        self.assertEqual(pc["offset_db"], 30)
        self.assertIn("unsatisfied", pc["note"])

    def test_explicit_offset_is_a_single_step(self):
        rec, code, calls = self.run_with(fail_below=-1000, offset=10)
        self.assertEqual((code, len(rec["precheck"]["steps"]), len(calls)), (1, 1, 1))


@unittest.skipUnless(HAVE_BUILD, "needs a build: JOBS=4 sh build.sh build")
class EndToEnd(unittest.TestCase):
    def run_row(self, rid, *flags):
        with tempfile.TemporaryDirectory() as d:
            buf = io.StringIO()
            with redirect_stdout(buf), redirect_stderr(buf):
                code = run_line.main([rid, "--build", str(BUILD), "--out", d, "--work", d + "/w", *flags])
            recs = [json.loads(p.read_text()) for p in Path(d).glob("*.json")]
        self.assertEqual(len(recs), 1, buf.getvalue())
        return code, recs[0]

    def test_zero_impairment_record_schema(self):
        code, rec = self.run_row("110B-C-3200VL-awgn", "--precheck", "zero", "--seconds", "10")
        self.assertEqual(code, 0)
        for k in SECTION5:
            self.assertIn(k, rec)
        self.assertEqual((rec["bit_errors"], rec["result"], rec["conformance"]), (0, "pass", False))
        self.assertEqual(rec["modem"]["repository"], "Alex-Pennington/mARScom-modem")
        self.assertEqual(len(rec["modem"]["commit"]), 40)
        self.assertEqual(rec["seeds"]["data"], 1)
        self.assertEqual(rec["duration"]["override"], "--seconds 10.0")
        self.assertEqual(rec["pass_line"]["max_errors"], 0)
        self.assertNotIn("/home/", json.dumps(rec))               # a public record names no local path
        self.assertNotIn(str(ROOT), json.dumps(rec))

    def test_known_bad_fails_and_gates(self):
        code, rec = self.run_row("110B-C-3200VL-awgn", "--precheck", "known-bad", "--seconds", "10")
        self.assertEqual(code, 0)                       # the pre-check is satisfied by a failing line
        self.assertEqual(rec["result"], "fail")
        self.assertGreater(rec["bit_errors"], rec["pass_line"]["max_errors"])
        self.assertEqual(rec["simulator"]["name"], "m110d_chan")
        self.assertIn("--seed", rec["simulator"]["command"])
        self.assertEqual(rec["precheck"]["snr_used_db"], 9 - 10)
        self.assertEqual(rec["precheck"]["offset_db"], 10)
        self.assertEqual(len(rec["precheck"]["steps"]), 1)

    def test_same_seeds_same_error_count(self):
        out = []
        for _ in range(2):
            _, rec = self.run_row("110B-C-3200VL-poor", "--seconds", "10", "--chan-seed", "5")
            out.append((rec["bit_errors"], rec["received_sha256"], rec["data"]["sha256"]))
        self.assertEqual(out[0], out[1])


if __name__ == "__main__":
    unittest.main()
