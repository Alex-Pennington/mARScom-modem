"""Conformance runner: pass-line maths, data patterns, bit counting and alignment, plans, exit codes,
and the record schema (plan Step 3). The end-to-end cases need a build (CONF_BUILD or ./build)
and skip without one."""
import hashlib
import io
import json
import math
import os
import subprocess
import sys
import tempfile
import unittest
import numpy as np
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

NUMPY_OLD = int(np.__version__.split(".")[0]) < 2
NUMPY_OLD_WHY = "runner qualification requires NumPy 2"
IQ_SHA256 = "5636ede9ae56c15c0d277f4b874787b6efc117ecac705e8ee9f1410a423cdadd"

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
        def fake_rx(plan, tools, y, work, expect_bytes, timing):
            timing["rx_s"] = 0.0
            got = work / "got.bin"
            got.write_bytes(b"")
            return got, {"acquired": True, "eom": False, "success": False, "messages": 1, "mode_decoded": "x"}, []

        calls = []

        def fake_chan(row, snr):
            calls.append(snr)
            return ["--snr", str(snr)], {"model": "mock", "snr_db": snr}

        def fake_count(data, got, progress):
            snr = calls[-1]
            errs = 0 if snr >= fail_below else 100
            return {"bits_sent": 8000, "bit_errors": errs, "method": "m", "delivered_bits": 8000,
                    "missing_bits": 0, "extra_bits": 0, "slip_hint": None}

        def fake_tx(plan, tools, row, nbits, seed, work, fs, timing):
            import numpy as np
            sig = work / "sig.wav"
            wr = R.WavWriter(sig, fs)
            wr.write(np.zeros(9600, dtype="int16"))
            wr.close()
            return sig, [], "mock"

        def fake_channel(tools, args, seed, src, dst):
            self.assertTrue(src.is_file())
            dst.write_bytes(src.read_bytes())
            return ["chan"], {}

        with tempfile.TemporaryDirectory() as d, \
                mock.patch.object(R, "channel_spec", fake_chan), mock.patch.object(R, "receive", fake_rx), \
                mock.patch.object(R, "count_errors_stream", fake_count), \
                mock.patch.object(R, "transmit", fake_tx), \
                mock.patch.object(R, "run_m110d_chan", fake_channel), \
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


class Streaming(unittest.TestCase):
    """The pieces that keep a row's memory flat give exactly what the whole-array forms gave."""

    def test_data_chunks_equal_the_whole_stream(self):
        rows = R.load_rows()
        for rid in ("110A-600L-2f-2ms-1hz", "110B-C-3200VL-awgn"):
            row = rows[rid]
            for nbytes in (1, 7, 4096, 3 * 4096 + 5):
                whole = b"".join(R.data_chunks(row, nbytes * 8, 3, chunk=4096))
                one = b"".join(R.data_chunks(row, nbytes * 8, 3, chunk=1 << 30))
                self.assertEqual(whole, one, (rid, nbytes))
                self.assertEqual(len(whole), nbytes)
        row = next(r for r in rows.values() if r.get("test_pattern"))
        self.assertEqual(R.make_data(row, 9000 * 8, 5)[0],
                         np.packbits(R.prbs2047_bits(9000 * 8, 5 % 2047)).tobytes())

    def test_count_errors_stream_equals_count_errors(self):
        rng = np.random.default_rng(2)
        sent = rng.bytes(20000)
        cases = [sent, sent[:15000], sent + b"\x01\x02", bytes(b ^ 1 for b in sent[:50]) + sent[50:],
                 sent[3:], b"", bytes(rng.bytes(20000))]
        with tempfile.TemporaryDirectory() as d:
            for i, got in enumerate(cases):
                f = Path(d) / f"g{i}"
                f.write_bytes(got)
                pieces = [sent[j:j + 777] for j in range(0, len(sent), 777)]
                self.assertEqual(R.count_errors_stream(iter(pieces), f), R.count_errors(sent, got), i)

    def test_wav_pieces_and_resampling(self):
        x = (np.random.default_rng(1).normal(size=9600 * 45) * 3000).astype(np.int16)
        with tempfile.TemporaryDirectory() as d:
            a, b = Path(d) / "a.wav", Path(d) / "b.wav"
            w = R.WavWriter(a, 9600)
            w.write(x[:100000])
            w.write(x[100000:])
            w.close()
            fs, y = R.read_wav(a)
            self.assertEqual(fs, 9600)
            self.assertTrue(np.array_equal(y, x))
            self.assertEqual(R.Wav(a).n, len(x))
            for fo in (9600, 48000, 8000):
                R.convert_wav(a, b, fo)
                fs2, z = R.read_wav(b)
                self.assertEqual(fs2, fo)
                self.assertTrue(np.array_equal(z, R.resample_i16(x, 9600, fo)), fo)

    @unittest.skipIf(NUMPY_OLD, NUMPY_OLD_WHY)
    def test_iq_digest_and_scipy_agreement(self):
        x = (np.random.default_rng(4).normal(size=9600 * 50) * 3000).astype(np.int16)
        up, fs = 10, 9600
        with tempfile.TemporaryDirectory() as d:
            a = Path(d) / "a.wav"
            w = R.WavWriter(a, fs)
            w.write(x)
            w.close()
            got = b"".join(R.iq_blocks(a))
        self.assertEqual(hashlib.sha256(got).hexdigest(), IQ_SHA256)
        try:
            from scipy.signal import hilbert, resample_poly
        except ImportError:
            return                                   # the runner needs no scipy; this is only a cross-check
        cyc = np.exp(2j * np.pi * (np.arange(48) * 5 % 48) / 48)
        ref = []
        n, c, p = len(x), fs * 20, fs
        for s in range(0, n, c):
            lo, hi = max(0, s - p), min(n, s + c + p)
            z = hilbert(resample_poly(x[lo:hi].astype(np.float64) / 32768, up, 1))
            a, m = (s - lo) * up, min(c, n - s) * up
            ref.append((z[a:a + m] * cyc[np.arange(s * up, s * up + m) % 48]).astype("<c8").tobytes())
        np.testing.assert_allclose(np.frombuffer(got, "<c8"), np.frombuffer(b"".join(ref), "<c8"),
                                   rtol=1.3e-7, atol=1e-13)

    def test_receiver_output_parsers(self):
        text = ('msg=1 start_s=0.5 mode=2400L success=0 eom=0 bytes=2 err="x y"\n  text="ab"\n  hex=0102\n'
                'msg=2 start_s=9 mode=2400L success=1 eom=1 bytes=5 err=""\n  text="abcde"\n  hex=6162636465\n'
                'msg=3 start_s=19 mode=2400L success=1 eom=1 bytes=5 err=""\n  text="vwxyz"\n  hex=7677787a79\n')
        with tempfile.TemporaryDirectory() as d:
            w = Path(d)
            (w / "o").write_text(text)
            n, best = R.parse_m110a_messages(w / "o", w)
            ref = max(R._hex_messages(text), key=lambda m: len(m["hex"]))
            self.assertEqual((n, best["head"], best["path"].read_bytes()), (3, ref["head"], ref["hex"]))
            self.assertEqual(sorted(p.name for p in w.glob("rx_msg*")), [best["path"].name])   # the others are gone
            raw = bytes(range(256)) * 9
            esc = "".join(chr(b) if 32 <= b < 127 and b != 92 else f"\\x{b:02x}" for b in raw)
            (w / "m").write_text(f"acquired=1\ntext={esc}\npayload=decoded\n")
            old = R.LINE_LIMIT
            try:
                for lim in (1 << 20, 7, 5):      # a line cut at any point must decode the same
                    R.LINE_LIMIT = lim
                    kv, have = R.decode_escaped_text(w / "m", w / "t")
                    self.assertEqual((kv, have, (w / "t").read_bytes()), ({"acquired": "1", "payload": "decoded"}, True, raw), lim)
            finally:
                R.LINE_LIMIT = old


# Reference values taken from scipy 1.11.4 (numpy 1.26.4) before the runner dropped scipy.
# Input: PCG64(7) normal samples * 3000, rounded to int16, 3001 of them, as float64.
RESAMPLE_SHA256 = {
    (5, 1): "f440c452b79efdccded2b5b55576a6c4c96970c2f35dc49b15585910d7696f49",
    (1, 5): "cd1cda407602c816c0731b6244eadcfea57959f4f8e7af9c0ff45c1c0b85386f",
    (5, 6): "a86cabde130cb6b18ea171736319a002d4a56ba3938e017903b11ae0dc751abb",
    (1, 6): "f8c484eb6ffa526d3cfc2f65137a5d5c25ef3f6ce800b6ccf45f300df8ac48e1",
    (6, 5): "fd7bc97fe760257051455d931f94e545fd46008be710370464ce076d73c59b19",
    (10, 1): "b750ab0b0e6a8db6d257626f70efcec62837692a95ad8811b328376761d76e22",
    (12, 1): "1e3f6884ded06b4ca28a68cd910018c9c49cb37a47f1a9d54cc2fd4319b69159",
    (2, 1): "3dc900f37f094af58d1c9818986447a05f896ee9084a83b10935942289d6d3e7",
    (5, 2): "1eaf5b1c81bc8dbe6bfd215d20d1e4b83302c2a7b67dfb41a03964c49db29239",
    (1, 2): "45e6ca23a30c0da6f70e5c451f348ed71bb1fb2721e0fda4743c6d70b97a56c5",
}
# (7, 3) is not here: two of its 141 taps need sin(+-12.117571663846343), a near-tie that glibc rounds
# up (0.4338837391175602) and the correct rounding, which the runner uses, rounds down (...601).
# No runner ratio hits a case like it; every ratio above agrees with scipy on glibc to the bit.
RESAMPLE_IQ_SHA256 = "685922ecd8f4a812ee1295bbdf33c5d013772fe60eef64839ddafd2ddefd180a"   # (x / 32768, 10, 1)
# scipy.io.wavfile.write(9600 Hz, int16 (arange(64) * 37 - 1000)): the canonical 44-byte header
WAV_SCIPY_HEX = (
    "52494646a400000057415645666d7420100000000100010080250000004b000002001000646174618000000018fc3dfc62fc87fcacfc"
    "d1fcf6fc1bfd40fd65fd8afdaffdd4fdf9fd1efe43fe68fe8dfeb2fed7fefcfe21ff46ff6bff90ffb5ffdaffffff240049006e009300"
    "b800dd00020127014c0171019601bb01e00105022a024f0274029902be02e30208032d03520377039c03c103e6030b04300455047a04"
    "9f04c404e9040e053305")
FFT_SHA256 = {    # fixed-order FFT of numpy default_rng(5).normal, drawn 1000, 2001, 4096 long in turn
    1000: "343776d31678e5b8f2c9b9f4249cdb428edd4e8c1c4f80380f479a998dd7e359",
    2001: "fda5749ccd4ed058e78fa4ed290829039310226cfed2e51b590085ebdf0acfe8",
    4096: "767caf58dcc460f1bf27c0608cae2dc369105d6cb9d0dcc92233e208458860f9",
}
PCG64_SHA256 = "23b1359f510ded78f15cabfa0d77497883f0b5b17d48c32a8daf69fc4c0cb25e"   # PCG64(7): 3001 normals, then 100000 bytes


def sha256(b):
    return hashlib.sha256(b).hexdigest()


class NoScipy(unittest.TestCase):
    """The runner needs numpy and the standard library only. Its WAV reader and writer, resampler
    and fixed-order FFT match their reference vectors."""

    def test_runner_lib_imports_with_scipy_blocked(self):
        code = ("import sys; sys.modules['scipy'] = None; sys.path.insert(0, %r); "
                "import runner_lib, run_line; print(sorted(m for m in sys.modules if m.startswith('scipy')))"
                % str(ROOT / "conformance"))
        r = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True)
        self.assertEqual((r.returncode, r.stdout.strip()), (0, "['scipy']"), r.stderr[-400:])   # only the None blocker

    def test_wav_writer_and_reader_match_scipy_bytes(self):
        fixture = bytes.fromhex(WAV_SCIPY_HEX)
        x = (np.arange(64) * 37 - 1000).astype(np.int16)
        with tempfile.TemporaryDirectory() as d:
            a = Path(d) / "a.wav"
            w = R.WavWriter(a, 9600)
            w.write(x[:10])
            w.write(x[10:])
            w.close()
            self.assertEqual(a.read_bytes(), fixture)
            fs, y = R.read_wav(a)
            self.assertEqual((fs, y.dtype, y.tolist()), (9600, np.dtype(np.int16), x.tolist()))
            b = Path(d) / "b.wav"
            b.write_bytes(fixture)                    # the scipy-written bytes read back the same
            fs, y = R.read_wav(b)
            self.assertEqual((fs, y.tolist()), (9600, x.tolist()))
            self.assertEqual((R.Wav(b).fs, R.Wav(b).n), (9600, 64))
            self.assertEqual(R.Wav(b).read(3, 9).tolist(), x[3:9].tolist())

    def test_wav_reader_refuses_what_it_cannot_score(self):
        import wave
        with tempfile.TemporaryDirectory() as d:
            for name, ch, width in (("stereo", 2, 2), ("eight", 1, 1)):
                f = Path(d) / f"{name}.wav"
                with wave.open(str(f), "wb") as w:
                    w.setnchannels(ch)
                    w.setsampwidth(width)
                    w.setframerate(8000)
                    w.writeframes(bytes(16))
                with self.assertRaises(R.RunError):
                    R.read_wav(f)
            junk = Path(d) / "junk.wav"
            junk.write_bytes(b"not a wav file at all")
            with self.assertRaises(R.RunError):
                R.read_wav(junk)

    def test_resample_poly_equals_the_scipy_outputs(self):
        g = np.random.Generator(np.random.PCG64(7))
        x = np.rint(g.normal(size=3001) * 3000).astype(np.int16).astype(np.float64)
        for (up, down), want in RESAMPLE_SHA256.items():
            y = R.resample_poly(x, up, down)
            self.assertEqual(len(y), -(-3001 * up // down), (up, down))
            self.assertEqual(sha256(y.tobytes()), want, (up, down))
        self.assertEqual(sha256(R.resample_poly(x / 32768, 10, 1).tobytes()), RESAMPLE_IQ_SHA256)
        self.assertEqual(sha256(g.bytes(100000)), PCG64_SHA256)       # the data stream the records are made from
        # gcd reduction, the identity ratio, and the empty signal behave as scipy's do
        self.assertEqual(R.resample_poly(x, 10, 2).tobytes(), R.resample_poly(x, 5, 1).tobytes())
        self.assertEqual(R.resample_poly(x, 3, 3).tobytes(), x.tobytes())
        self.assertEqual(len(R.resample_poly(x[:0], 5, 6)), 0)

    def test_filter_design_does_not_use_numpy_transcendentals(self):
        # numpy's sin and exp round differently on AVX-512 CPUs (SVML / AVX512F loops), so the design
        # is built from correctly rounded sin and exp and numpy's pairwise sum written out
        with mock.patch.object(np, "sin", side_effect=AssertionError), mock.patch.object(np, "exp", side_effect=AssertionError), \
                mock.patch.object(np, "cos", side_effect=AssertionError), mock.patch.object(np, "sinc", side_effect=AssertionError), \
                mock.patch.object(np, "i0", side_effect=AssertionError), mock.patch.object(np, "sum", side_effect=AssertionError):
            R._FILTERS.clear()
            R._resample_filter(5, 6)
            R._cyc48()
        R._FILTERS.clear()

    def test_correct_rounding_and_numpy_pairwise_sum(self):
        self.assertEqual(R._cr_sincos(12.117571663846343)[0], -0.4338837391175601)    # exact: ...60146503 rounds down
        self.assertEqual(R._cr_sincos(0.5), (math.sin(0.5), math.cos(0.5)))
        self.assertEqual(R._cr_exp(1.0), math.e)
        rng = np.random.default_rng(2)
        for n in list(range(1, 400)) + [1001, 2401]:
            a = rng.normal(size=n)
            self.assertEqual(R._np_sum(list(a)), float(np.sum(a)), n)

    def test_cyc48_is_the_numpy_exp_table(self):
        old = np.exp(2j * np.pi * (np.arange(48) * 5 % 48) / 48)
        self.assertEqual(R._cyc48().tobytes(), old.tobytes())

    def test_resample_poly_equals_scipy_when_scipy_is_there(self):
        try:
            from scipy.signal import resample_poly
        except ImportError:
            self.skipTest("scipy is not installed (which is the point)")
        rng = np.random.default_rng(11)
        for up, down in ((5, 1), (1, 5), (5, 6), (6, 5), (1, 6), (10, 1), (12, 1)):
            for n in (1, 2, 40, 4999):
                x = rng.normal(size=n) * 10.0 ** rng.integers(-3, 5, size=n)
                self.assertEqual(R.resample_poly(x, up, down).tobytes(), resample_poly(x, up, down).tobytes(),
                                 (up, down, n))

    @unittest.skipIf(NUMPY_OLD, NUMPY_OLD_WHY)
    def test_fft_digest_and_numpy_agreement(self):
        g = np.random.default_rng(5)
        for n, want in FFT_SHA256.items():
            v = g.normal(size=n)
            f = R._fft_full(v)
            self.assertEqual(sha256(f.tobytes()), want, n)
            np.testing.assert_allclose(f, np.fft.fft(v), rtol=0, atol=1e-11)
            np.testing.assert_allclose(R._transform(f, 1)/n, v, rtol=0, atol=1e-12)
            self.assertTrue(np.allclose(np.fft.ifft(f).real, v, atol=1e-12))


class SelfCheck(unittest.TestCase):
    """conformance/selfcheck.py: the stored-vector check a board runs before its records are trusted."""

    @unittest.skipIf(NUMPY_OLD, NUMPY_OLD_WHY)
    def test_passes_under_isolated_mode_and_writes_nothing(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d) / "b"
            import shutil
            shutil.copytree(ROOT / "conformance", root / "conformance",
                            ignore=shutil.ignore_patterns("records", "findings", "tables", "simulator", "__pycache__"))
            before = sorted(str(p) for p in root.rglob("*"))
            r = subprocess.run([sys.executable, "-I", str(root / "conformance" / "selfcheck.py")], capture_output=True,
                               text=True, cwd=d)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertEqual(r.stdout.count("PASS "), 10, r.stdout)
            self.assertIn("selfcheck OK numpy=", r.stdout)
            self.assertEqual(sorted(str(p) for p in root.rglob("*")), before)       # no __pycache__, nothing

    def test_a_wrong_digest_fails_with_exit_1(self):
        sys.path.insert(0, str(ROOT / "conformance"))
        import selfcheck
        with mock.patch.dict(selfcheck.RESAMPLE, {(5, 1): "0" * 64}), redirect_stdout(io.StringIO()) as out:
            self.assertEqual(selfcheck.main(), 1)
        self.assertIn("FAIL resample 5/1", out.getvalue())
        self.assertIn("selfcheck FAILED", out.getvalue())

    def test_iq_digest_is_shared_by_qualified_architectures(self):
        sys.path.insert(0, str(ROOT / "conformance"))
        import selfcheck
        self.assertEqual(set(selfcheck.IQ_SERIAL), {"x86_64", "aarch64"})
        self.assertEqual(len(set(selfcheck.IQ_SERIAL.values())), 1)
        with mock.patch("platform.machine", return_value="riscv64"), redirect_stdout(io.StringIO()) as out:
            self.assertEqual(selfcheck.main(), 1)                       # no digest for it: not a pass
        self.assertIn("no stored digest for riscv64", out.getvalue())
        with mock.patch("platform.machine", return_value="AMD64"), redirect_stdout(io.StringIO()) as out:
            if not NUMPY_OLD:
                self.assertEqual(selfcheck.main(), 0, out.getvalue())


class Provenance(unittest.TestCase):
    """modem.commit without git (mARScom-modem#29): --modem-commit and --no-git-metadata."""
    SHA = "0123456789abcdef0123456789abcdef01234567"

    def test_no_git_metadata_makes_no_git_call(self):
        def boom(*a, **k):
            raise AssertionError("git was called")
        with mock.patch.object(R, "git", boom), mock.patch.object(R, "_run", boom):
            self.assertEqual(R.repo_state(None, False), ("", False))
            self.assertEqual(R.repo_state(self.SHA, False), (self.SHA, False))

    def test_given_commit_is_the_record_when_there_is_no_git_metadata(self):
        with mock.patch.object(R, "git", return_value=""):          # a bundle: no .git
            self.assertEqual(R.repo_state(self.SHA), (self.SHA, False))
            self.assertEqual(R.repo_state(None), ("", False))       # as before: empty commit
        with mock.patch.object(R, "_run", side_effect=FileNotFoundError("git")):    # git not installed
            self.assertEqual(R.repo_state(self.SHA), (self.SHA, False))
            self.assertEqual(R.repo_state(None), ("", False))

    def test_checkout_refuses_a_commit_that_is_not_head(self):
        head = R.git("rev-parse", "HEAD")
        if not head:
            self.skipTest("not a git checkout")
        other = self.SHA if head != self.SHA else "f" * 40
        with self.assertRaises(R.RunError):
            R.repo_state(other)
        self.assertEqual(R.repo_state(head)[0], head)
        self.assertEqual(R.repo_state(None)[0], head)
        self.assertEqual(R.repo_state(other, False)[0], other)      # no git metadata: nothing to compare with

    def test_commit_must_be_a_full_lowercase_id(self):
        for bad in ("", "abc123", self.SHA.upper(), self.SHA[:-1], self.SHA + "0", "g" * 40, "HEAD"):
            with self.assertRaises(R.RunError, msg=bad):
                R.repo_state(bad, False)

    def test_command_line_flags(self):
        out = io.StringIO()
        with tempfile.TemporaryDirectory() as d, redirect_stdout(out), redirect_stderr(out):
            with mock.patch.object(R, "git", return_value=""):
                code = run_line.main(["110B-C-3200VL-awgn", "--out", d, "--modem-commit", "abc"])
            self.assertEqual(code, R.EXIT_ERROR)                    # refused before any work
            head = R.git("rev-parse", "HEAD")
            if head:
                code = run_line.main(["110B-C-3200VL-awgn", "--out", d, "--modem-commit", self.SHA
                                      if head != self.SHA else "f" * 40])
                self.assertEqual(code, R.EXIT_ERROR)
            self.assertEqual(list(Path(d).glob("*.json")), [])
        self.assertIn("RUN ERROR", out.getvalue())


class BundledPylib(unittest.TestCase):
    def test_directory_is_added_only_when_it_exists(self):
        with tempfile.TemporaryDirectory() as d:
            saved = list(sys.path)
            try:
                self.assertIsNone(R.add_bundled_pylib(d))               # a git checkout: nothing happens
                self.assertEqual(sys.path, saved)
                (Path(d) / "pylib").mkdir()
                self.assertEqual(R.add_bundled_pylib(d), Path(d) / "pylib")
                self.assertEqual(sys.path[0], str(Path(d) / "pylib"))
                self.assertIsNone(R.add_bundled_pylib(d))               # not added twice
                self.assertEqual(sys.path.count(str(Path(d) / "pylib")), 1)
            finally:
                sys.path[:] = saved

    def test_default_is_pylib_beside_the_conformance_directory(self):
        self.assertEqual(R.REPO / "pylib", Path(R.__file__).resolve().parents[1] / "pylib")

    def test_a_bundle_run_under_isolated_mode_imports_numpy_from_pylib(self):
        import shutil
        with tempfile.TemporaryDirectory() as d:
            root = Path(d) / "bundle"
            shutil.copytree(ROOT / "conformance", root / "conformance",
                            ignore=shutil.ignore_patterns("records", "findings", "tables", "simulator", "__pycache__"))
            (root / "pylib").mkdir()
            real = Path(np.__file__).resolve().parent
            try:
                (root / "pylib" / "numpy").symlink_to(real)
                libs = real.parent / "numpy.libs"
                if libs.is_dir():
                    (root / "pylib" / "numpy.libs").symlink_to(libs)
            except OSError:
                self.skipTest("cannot symlink")
            code = ("import sys; sys.path.insert(0, %r); import runner_lib, numpy; print(numpy.__file__)"
                    % str(root / "conformance"))
            env = dict(os.environ, PYTHONPATH=str(Path(d) / "decoy"))     # -I must ignore this
            r = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True, env=env)
            self.assertEqual(r.returncode, 0, r.stderr[-400:])
            self.assertTrue(r.stdout.strip().startswith(str(root / "pylib")), r.stdout)


class MemoryGuard(unittest.TestCase):
    def test_monitor_reads_the_row_and_its_children(self):
        import subprocess
        m = R.RssMonitor(interval=0.02).start()
        m.stage("a")
        p = subprocess.Popen([sys.executable, "-c", "x = bytearray(150 * 2**20); import time; time.sleep(1)"])
        p.wait()
        m.stop()
        self.assertGreater(m.report()["peak_mb"], 150)
        self.assertGreater(m.report()["by_stage_mb"]["a"], 150)

    def test_limit_stops_the_run_as_a_run_error(self):
        import subprocess
        R.MON = R.RssMonitor(60, interval=0.02).start()
        try:
            r = R._run([sys.executable, "-c", "x = bytearray(300 * 2**20); import time; time.sleep(20)"])
            self.fail("the child should have been stopped")
        except R.RunError as e:
            self.assertIn("--max-rss-mb", str(e))
        finally:
            R.MON.stop()
            R.MON = None

    def test_monitor_falls_back_when_proc_cannot_be_listed(self):
        # A confined cluster slot exposes /proc/self but not the /proc directory
        # (greybeard-pi-cluster#28 smoke: "[Errno 13] Permission denied: '/proc'").
        import subprocess
        from unittest import mock
        real = os.listdir
        def listdir(path="."):
            if str(path) == "/proc":
                raise PermissionError(13, "Permission denied", "/proc")
            return real(path)
        with mock.patch.object(R.os, "listdir", listdir):
            m = R.RssMonitor(interval=0.02).start()
            m.stage("a")
            subprocess.run([sys.executable, "-c", "x = bytearray(150 * 2**20)"], check=True)
            m.stop()
        rep = m.report()
        self.assertFalse(m.tree_ok)
        self.assertGreater(rep["peak_mb"], 150)
        self.assertGreater(rep["by_stage_mb"]["a"], 150)
        self.assertIn("/proc not listable", rep["method"])

    def test_fallback_still_applies_the_limit(self):
        import subprocess
        from unittest import mock
        real = os.listdir
        def listdir(path="."):
            if str(path) == "/proc":
                raise PermissionError(13, "Permission denied", "/proc")
            return real(path)
        with mock.patch.object(R.os, "listdir", listdir):
            m = R.RssMonitor(60, interval=0.02).start()
            subprocess.run([sys.executable, "-c", "x = bytearray(300 * 2**20)"], check=True)
            m.stop()
        with self.assertRaises(R.RunError):
            m.check()

    def test_command_line_exit_code(self):
        with tempfile.TemporaryDirectory() as d, redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            if not HAVE_BUILD:
                self.skipTest("needs a build")
            code = run_line.main(["110B-C-3200VL-awgn", "--build", str(BUILD), "--out", d, "--work", d + "/w",
                                  "--precheck", "zero", "--seconds", "10", "--max-rss-mb", "20"])
            self.assertEqual(code, R.EXIT_ERROR)
            self.assertEqual(list(Path(d).glob("*.json")), [])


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
        mem = rec["run_time"]["memory"]
        self.assertGreater(mem["peak_mb"], 0)
        self.assertEqual(set(mem["by_stage_mb"]) - {"start"}, {"tx", "channel", "rx", "score"})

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

    def test_modem_commit_and_no_git_metadata_run_without_git(self):
        sha = "ab" * 20
        calls = []
        real_run = R._run

        def watch(cmd, **kw):
            calls.append(str(cmd[0]))
            return real_run(cmd, **kw)

        def boom(*a, **k):
            raise AssertionError("git was called")
        with mock.patch.object(R, "_run", watch), mock.patch.object(R, "git", boom):
            code, rec = self.run_row("110B-C-3200VL-awgn", "--seconds", "10",
                                     "--modem-commit", sha, "--no-git-metadata")
        self.assertEqual(rec["precheck"] if "precheck" in rec else None, None)
        self.assertEqual((rec["modem"]["commit"], rec["modem"]["tree_dirty"], rec["simulator"]["commit"]),
                         (sha, False, sha))
        self.assertFalse([c for c in calls if Path(c).name == "git"], calls)

    def test_same_seeds_same_error_count(self):
        out = []
        for _ in range(2):
            _, rec = self.run_row("110B-C-3200VL-poor", "--seconds", "10", "--chan-seed", "5")
            out.append((rec["bit_errors"], rec["received_sha256"], rec["data"]["sha256"]))
        self.assertEqual(out[0], out[1])


HAVE_LAN = HAVE_BUILD and (BUILD / "bM/bin/m110_lan").exists() and (BUILD / "bM/bin/m110d_rx").exists()

# the keys a file record has always had, in order: --rx-path file adds none
FILE_RECORD_KEYS = ["schema", "record_class", "conformance", "edition", "row_id", "table", "kind", "source",
                    "procedure_source", "rate_bps", "interleaver", "waveform", "mode_run", "channel", "simulator",
                    "modem", "seeds", "data", "duration", "bits_sent", "bit_errors", "alignment", "receiver",
                    "received_sha256", "pass_line", "result", "run_status", "run_time"]


class StreamPieces(unittest.TestCase):
    """The feed of the stream path: 48 kHz s16le in 10 ms pieces, then the tail of zeros."""

    def make_wav(self, d, n=48000 * 2 + 123):
        import stream_rx
        p = Path(d) / "x.wav"
        w = R.WavWriter(p, 48000)
        x = (np.arange(n) % 1000 - 500).astype("<i2")
        w.write(x)
        w.close()
        return p, x, stream_rx

    def test_pieces_are_10_ms_in_order_and_end_in_the_tail(self):
        with tempfile.TemporaryDirectory() as d:
            p, x, stream_rx = self.make_wav(d)
            pieces = list(stream_rx.pcm_pieces(p))
            self.assertEqual({len(b) for b in pieces[:90]}, {960})
            raw = b"".join(pieces)
            self.assertEqual(raw[:2 * len(x)], x.tobytes())
            tail = raw[2 * len(x):]
            self.assertEqual(tail, bytes(len(tail)))
            self.assertGreaterEqual(len(tail) // 2, int(stream_rx.STREAM_TAIL_S * 48000) - 480)

    def test_pace_holds_the_feed_to_real_time_multiple(self):
        import time
        with tempfile.TemporaryDirectory() as d:
            p, x, stream_rx = self.make_wav(d, 4800)
            with mock.patch.object(stream_rx, "STREAM_TAIL_S", 0.0):
                t = time.monotonic()
                list(stream_rx.pcm_pieces(p, pace=1.0))
            self.assertGreaterEqual(time.monotonic() - t, 0.08)           # 0.1 s of audio, in real time
            with mock.patch.object(stream_rx, "STREAM_TAIL_S", 0.0):
                t = time.monotonic()
                list(stream_rx.pcm_pieces(p))
            self.assertLess(time.monotonic() - t, 0.05)

    def test_input_that_is_not_48_khz_is_refused(self):
        with tempfile.TemporaryDirectory() as d:
            import stream_rx
            p = Path(d) / "x.wav"
            w = R.WavWriter(p, 9600)
            w.write(np.zeros(100, "<i2"))
            w.close()
            with self.assertRaises(R.RunError):
                list(stream_rx.pcm_pieces(p))

    def test_unknown_path_is_a_run_error(self):
        with self.assertRaises(R.RunError):
            R.run_line("110A-2400L-1fixed", rx_path="live")


class StreamAppDResampler(unittest.TestCase):
    """live_110d's one scipy call is served by R.resample_poly: no scipy needed, and the station's output."""

    def test_live_110d_loads_with_scipy_blocked_and_leaves_sys_modules_alone(self):
        code = ("import sys; sys.modules['scipy'] = None; sys.path.insert(0, %r); import runner_lib, stream_rx; "
                "L = stream_rx._live('live_110d'); a = L.Audio(); import numpy as np; "
                "x = (np.arange(4920 * 2) * 37 %% 20000 - 10000).astype('<i2').tobytes(); "
                "out = b''.join(a.push(x)); print(len(out), sys.modules['scipy'])" % str(ROOT / "conformance"))
        r = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True)
        self.assertEqual((r.returncode, r.stdout.split()[1:]), (0, ["None"]), r.stderr[-400:])
        self.assertGreater(int(r.stdout.split()[0]), 0)

    def test_audio_equals_the_one_with_scipy(self):
        try:
            from scipy.signal import resample_poly as sp_rp
        except Exception:
            self.skipTest("no scipy that loads with this numpy")
        import stream_rx
        L = stream_rx._live("live_110d")
        rng = np.random.default_rng(3)
        for i in range(20):
            x = rng.integers(-32768, 32768, 4920).astype("<i2").astype(float)
            self.assertEqual(sp_rp(x, 1, 6).tobytes(), R.resample_poly(x, 1, 6).tobytes(), i)
        pcm = rng.integers(-20000, 20000, 4920 * 3).astype("<i2").tobytes()
        got = b"".join(L.Audio().push(pcm))
        ref = []
        buf = bytes(120)
        buf += pcm
        while len(buf) >= (4800 + 120) * 2:
            y = sp_rp(np.frombuffer(buf, "<i2", 4920).astype(float), 1, 6)[10:-10]
            ref.append(np.clip(np.round(y), -32768, 32767).astype("<i2").tobytes())
            buf = buf[9600:]
        self.assertEqual(got, b"".join(ref))


@unittest.skipUnless(HAVE_LAN, "needs a build with m110_lan and m110d_rx: JOBS=4 sh build.sh build")
class StreamEndToEnd(unittest.TestCase):
    """--rx-path stream, one short line per waveform family, scored by the same rules as the file path.
    Zero impairment: the live receivers must deliver every bit of 10 s of data."""
    ROWS = {"serial": "110A-2400L-1fixed", "appc": "110B-C-3200VL-awgn", "appd": "110D-D-wid3L-awgn"}
    COMMAND = {"serial": "m110_lan", "appc": "appc_rx", "appd": "m110d_rx"}

    def run_row(self, rid, *flags):
        with tempfile.TemporaryDirectory() as d:
            buf = io.StringIO()
            with redirect_stdout(buf), redirect_stderr(buf):
                code = run_line.main([rid, "--build", str(BUILD), "--out", d, "--work", d + "/w", "--seconds", "10",
                                      "--precheck", "zero", *flags])
            files = sorted(Path(d).glob("*.json"))
            recs = [json.loads(p.read_text()) for p in files]
        self.assertEqual(len(recs), 1, buf.getvalue())
        return code, recs[0], files[0].name

    def stream_row(self, fam, *flags):
        if fam == "appd":
            try:
                import scipy.signal  # noqa: F401  (tools/live_110d.py resamples with it)
            except ImportError:
                self.skipTest("tools/live_110d.py needs scipy")
        return self.run_row(self.ROWS[fam], "--rx-path", "stream", *flags)

    def check_stream_record(self, fam, code, rec, name):
        self.assertEqual(code, 0, rec["receiver"])
        self.assertEqual((rec["bit_errors"], rec["result"], rec["rx_path"]), (0, "pass", "stream"))
        self.assertEqual(rec["bits_sent"], rec["alignment"]["delivered_bits"])
        self.assertTrue(rec["receiver"]["acquired"] and rec["receiver"]["eom"], rec["receiver"])
        self.assertTrue(name.endswith("__d1c1__stream.json"), name)
        self.assertEqual(Path(rec["modem"]["rx_command"][0]).name, self.COMMAND[fam])
        self.assertEqual(rec["mode_run"]["rx_tool"], self.COMMAND[fam])
        self.assertEqual(rec["rx_stream"]["pace"], "unpaced")
        self.assertNotIn("/home/", json.dumps(rec))
        self.assertNotIn(str(ROOT), json.dumps(rec))

    def test_serial_m110_lan(self):
        code, rec, name = self.stream_row("serial")
        self.check_stream_record("serial", code, rec, name)
        cmd = rec["modem"]["rx_command"]
        for flag in ("--rx-in", "-", "--rx-fast", "--rx-max", "0", "--bind", "127.0.0.1"):
            self.assertIn(flag, cmd)
        self.assertNotIn("--rx-110d", cmd)
        self.assertEqual(rec["receiver"]["mode_decoded"], "2400L")

    def test_appc_stream_decoder(self):
        code, rec, name = self.stream_row("appc")
        self.check_stream_record("appc", code, rec, name)
        self.assertIn("--stream-48k", rec["modem"]["rx_command"])
        self.assertTrue(rec["receiver"]["station_delivers"])

    def test_appd_stream_decoder(self):
        code, rec, name = self.stream_row("appd")
        self.check_stream_record("appd", code, rec, name)
        self.assertEqual(rec["modem"]["rx_command"][1:], ["--stream", "-v"])
        self.assertTrue(rec["receiver"]["station_delivers"])

    def test_paced_feed_gives_the_same_result(self):
        _, fast, _ = self.stream_row("appc")
        _, paced, _ = self.stream_row("appc", "--stream-pace", "20")
        for k in ("bit_errors", "received_sha256", "result"):
            self.assertEqual(fast[k], paced[k], k)
        self.assertEqual(paced["rx_stream"]["pace"], "20 x real time")

    def test_stream_scoring_uses_the_file_paths_pass_line(self):
        _, srec, _ = self.stream_row("serial")
        _, frec, name = self.run_row(self.ROWS["serial"])
        self.assertEqual(srec["pass_line"], frec["pass_line"])
        self.assertEqual((srec["bits_sent"], srec["data"]["sha256"]), (frec["bits_sent"], frec["data"]["sha256"]))
        self.assertEqual(srec["received_sha256"], frec["received_sha256"])

    def test_file_mode_record_is_unchanged(self):
        """The default and --rx-path file give the same record, with the keys a file record always had, no
        rx_path, and the file record's name (no suffix)."""
        _, default, n1 = self.run_row("110B-C-3200VL-awgn")
        _, explicit, n2 = self.run_row("110B-C-3200VL-awgn", "--rx-path", "file")
        self.assertEqual(list(default), FILE_RECORD_KEYS + ["precheck"])   # a --precheck run adds its block
        self.assertEqual(n1, n2)
        self.assertEqual(n1, "110B-C-3200VL-awgn__precheck-zero__d1c1.json")
        for r in (default, explicit):
            r.pop("run_time")
        self.assertEqual(default, explicit)
        self.assertEqual(default["mode_run"]["rx_tool"], "appc_rx")
        self.assertFalse(any("--stream" in c for c in default["modem"]["rx_command"]))


if __name__ == "__main__":
    unittest.main()
