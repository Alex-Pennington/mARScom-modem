# SPDX-License-Identifier: GPL-3.0-or-later
"""Appendix D station receive on private loopback, without a station or sound card."""
import base64
import contextlib
import io
import json
import os
from pathlib import Path
import select
import socket
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
TOOLS = HERE.parent / "tools"
sys.path[:0] = [str(HERE), str(TOOLS)]
import modem_build
from test_live_110a import free_rtp_modem_base, rtp, sr
from modem_payload import unescape_110d
from live_110d import ModemOutput


def setUpModule():
    """The real m110d_tx and m110d_rx (tests/modem_build.py: built from this checkout, or the stamped CONF_BUILD
    build) and the recordings made from them; GALE_M110D_TX and GALE_M110D_RX name programs of your own."""
    modem_build.ensure(["m110d_tx", "m110d_rx"], recordings=True).export()


class LiveD(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name)
        self.port = free_rtp_modem_base()
        self.feed = socket.socket(socket.AF_UNIX, socket.SOCK_SEQPACKET)
        self.addCleanup(self.feed.close)
        self.feed.bind(str(self.work / "rx"))
        self.feed.listen()
        self.feed.settimeout(3)

    def start(self, modem):
        self.p = subprocess.Popen([sys.executable, "-I", TOOLS / "live_110d.py", "--modem", modem,
                                   "--group", "127.0.0.1", "--port", str(self.port),
                                   "--status", self.work / "ready", "--feed", self.feed.getsockname(), "--radio", "test"],
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE, bufsize=0)
        self.addCleanup(self.p.communicate, timeout=5)
        self.addCleanup(self.p.terminate)

    def wait_ready(self):
        for _ in range(500):
            if (self.work / "ready").exists():
                break
            if self.p.poll() is not None:
                self.fail(self.p.stderr.read())
            time.sleep(.01)
        else:
            self.fail("live-110d did not join the stream")

    def events(self, count):
        records = []
        while sum(r["event"] == "feed" for r in records) < count:
            self.assertTrue(select.select([self.p.stdout], [], [], 3)[0], "missing journal event")
            records.append(json.loads(self.p.stdout.readline()))
        return records

    def test_split_lines_and_long_payload(self):
        output = ModemOutput()
        self.assertEqual(list(output.read(b"a" * 65536)), [])
        self.assertLess(len(output.partial), 1024)
        self.assertEqual(list(output.read(b"\nsyn")), [])
        self.assertEqual(list(output.read(b"c\nmessage=3\ntext=" + b"x" * 4096)), [])
        (fields, lines, skipped), = output.read(b"y\n\n")
        self.assertEqual(list(lines), ["[redacted]", "sync"])
        self.assertEqual(skipped, 0)
        self.assertEqual(fields, {"message": "3", "text": "x" * 4096 + "y"})

    def test_recorded_burst_journal(self):
        """The journal and the feed message over the real m110d_rx's own output (tests/recordings, made by
        make_recordings.py from m110d_tx audio of two bursts: one cut short, one whole). Every expected value
        is read from the recorded fields or counted in the recording file; none is written here."""
        import math
        import recording
        from live_110d import Stream, burst, journal

        header, body = recording.load("m110d_rx_stream.txt", "m110d_rx")
        reports = list(ModemOutput().read(body))
        self.assertGreaterEqual(len(reports), 2, header)
        self.assertEqual({f.get("eom") for f, _, _ in reports if f.get("text")} - {None}, {"0", "1"},
                         "the recording holds a burst without EOM and one with")

        def number(fields, name):
            v = float(fields[name]) if name in fields else None
            return v if v is not None and math.isfinite(v) else None

        # The log lines before each report, counted from the recording file itself: a line outside a
        # report (which starts at message= or failed_burst= and ends at a blank line) and not blank.
        from live_110d import MODEM_LINES
        logs, count, inside = [], 0, False
        for line in body.decode("ascii", "replace").split("\n"):
            if inside:
                if not line:
                    inside = False
            elif line.startswith(("message=", "failed_burst=")):
                logs.append(count)
                count, inside = 0, True
            elif line:
                count += 1
        self.assertEqual(len(logs), len(reports))
        for (fields, lines, skipped), logged in zip(reports, logs):
            with self.subTest(burst=fields.get("message")):
                rec = journal(fields, skipped)
                eom = fields.get("eom") == "1"
                self.assertEqual((rec["burst"], rec["wid"], rec["interleaver"], rec["eom"], rec["bytes"]),
                                 (int(fields["message"]), int(fields["wid"]) if "wid" in fields else None,
                                  fields.get("interleaver"), eom, int(fields.get("bytes", 0))))
                self.assertEqual(rec["end_reason"], fields.get("end_reason", "eom" if eom else "no-eom"))
                evm, snr = number(fields, "evm_db"), number(fields, "eq_snr_db")
                self.assertEqual((rec["evm_db"], rec["snr_db"]), (evm, snr))
                self.assertEqual(rec["quality_db"], evm if evm is not None else snr)
                self.assertEqual(rec["input_level_dbfs"], number(fields, "input_level_dbfs"))
                off = number(fields, "freq_offset_hz")
                self.assertEqual(rec["carrier_offset_hz"], off if off is not None and abs(off) <= 300 else None)
                self.assertEqual((len(lines), skipped), (min(logged, MODEM_LINES), max(0, logged - MODEM_LINES)))
                self.assertEqual(rec["modem_lines_skipped"], max(0, logged - MODEM_LINES))
                if fields.get("text"):
                    text = fields["text"]
                    self.assertNotIn(text[:32], json.dumps(rec), "the payload is not journaled")
                    msg = burst(fields, Stream(), 0)
                    self.assertEqual((msg["complete"], msg["modem_verdict"]), (eom, "accepted" if eom else "no-eom"))
                    self.assertEqual(base64.b64decode(msg["data_b64"]), unescape_110d(text))
                    self.assertEqual(msg["mode"], "D" + fields["wid"] + fields["interleaver"][0].upper())
                    self.assertIsNone(msg["quality_db"], "EVM stays diagnostic")
                    self.assertEqual((msg["rate"], msg["bf"]), (int(fields["rate"]), int(fields["bf"])))

    def test_no_preamble(self):
        import numpy as np
        from live_110d import journal
        from scipy.io import wavfile

        rx = self.modem("m110d_rx")
        # Use a native rate so the resampler does not filter the known RMS.
        noise = np.random.default_rng(246).normal(0, 3276.8, 19200).astype("<i2")
        wav = io.BytesIO()
        wavfile.write(wav, 9600, np.pad(noise, (19200, 28800)))
        out = subprocess.check_output([rx, "--stream", "-v"], stderr=subprocess.STDOUT,
                                      input=wav.getvalue())
        (fields, _, skipped), = ModemOutput().read(out)
        rec = journal(fields, skipped)
        self.assertEqual(rec["end_reason"], "no-preamble")
        self.assertFalse(rec["eom"])
        self.assertAlmostEqual(rec["input_level_dbfs"], -20, delta=0.3)
        for key in ("wid", "interleaver", "quality_db", "carrier_offset_hz"):
            self.assertIsNone(rec[key])

    def test_lost_sync_before_first_block(self):
        from live_110d import HEADER, journal
        from scipy.io import wavfile

        rx = self.modem("m110d_rx")
        rate, samples = wavfile.read(HERE / "fixtures/appd.wav")
        truncated = samples[:round(1.35 * rate)].tobytes()
        out = subprocess.check_output([rx, "--stream", "-v"], stderr=subprocess.STDOUT,
                                      input=HEADER + truncated + bytes(48000))
        (fields, _, skipped), = ModemOutput().read(out)
        rec = journal(fields, skipped)
        self.assertEqual((rec["wid"], rec["interleaver"], rec["bytes"], rec["eom"], rec["end_reason"]),
                         (7, "short", 0, False, "lost-sync"))
        self.assertLess(rec["quality_db"], 0)
        self.assertLess(rec["input_level_dbfs"], 0)
        self.assertAlmostEqual(rec["carrier_offset_hz"], 0, delta=1)

    def test_receiver_exit(self):
        self.start("/bin/false")
        _, err = self.p.communicate(timeout=5)
        self.assertNotEqual(self.p.returncode, 0)
        self.assertRegex(err.decode(), r"^ERROR .*m110d_rx.*exit.*1\n\Z")

    def modem(self, name):
        return os.environ["GALE_" + name.upper()]       # set by setUpModule

    def test_gale_tx_grid(self):
        import gale_key
        import gale_tx
        import live_110d

        rx = self.modem("m110d_rx")
        src, wav = self.work / "payload", self.work / "burst.wav"
        modes = [f"D{wid}{il}" for wid in range(8, 14) for il in "USML"]
        with patch.object(gale_tx, "APPD_TX", str(self.modem("m110d_tx"))):
            # Appendix D Table D-XXXVII. At 34 and 94 bytes the 32-bit
            # EOM straddles the first block of D13U and D8U respectively.
            for size in (30, 34, 94):
                payload = bytes(range(size))
                src.write_bytes(payload)
                audio = live_110d.Audio()
                feed = bytearray(live_110d.HEADER)
                for mode in modes:
                    with contextlib.redirect_stdout(io.StringIO()):
                        rc = gale_tx.main(["--waveform", "110d", "--mode", mode,
                                           "--in", str(src), "--out", str(wav)])
                    self.assertEqual(rc, 0, mode)
                    pcm = gale_key.to_out_rate(*gale_key.load_wav(str(wav)))
                    for piece in audio.push(pcm.tobytes() + bytes(2 * 96000)):
                        feed.extend(piece)
                out = subprocess.check_output([rx, "--stream", "-v"], stderr=subprocess.STDOUT, input=bytes(feed))
                reports = list(ModemOutput().read(out))
                self.assertEqual(len(reports), len(modes), size)
                for mode, (fields, _, _) in zip(modes, reports):
                    with self.subTest(size=size, mode=mode):
                        msg = live_110d.burst(fields, live_110d.Stream(), 0)
                        self.assertIsNotNone(msg)
                        self.assertEqual(msg["mode"], mode)
                        self.assertEqual(msg["modem_verdict"], "accepted")
                        self.assertEqual(base64.b64decode(msg["data_b64"]), payload)

    def test_recorded_and_live(self):
        import numpy as np
        from scipy.io import wavfile
        from scipy.signal import resample_poly

        rx = self.modem("m110d_rx")
        wav = HERE / "fixtures/appd.wav"
        recorded = subprocess.check_output([rx, "--stream"], input=wav.read_bytes()).decode()
        fields = dict(line.split("=", 1) for line in recorded.splitlines() if "=" in line)
        expected = unescape_110d(fields["text"])
        self.assertEqual(expected, b"Appendix D loopback payload")
        rate, samples = wavfile.read(wav)
        self.assertEqual(rate, 8000)
        pcm = np.round(resample_poly(samples.astype(float), 6, 1)).astype(">i2").tobytes()
        self.start(rx)
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            self.wait_ready()
            start = time.time()
            s.sendto(sr(0x1234, start, 0), ("127.0.0.1", self.port + 1))
            audio = pcm + bytes(3 * 96000)
            for i in range(0, len(audio), 960):
                time.sleep(max(0, start + (i + 960) / 96000 - time.time()))
                s.sendto(rtp(i // 960, i // 2, audio[i:i+960]), ("127.0.0.1", self.port))
                if select.select([self.feed], [], [], 0)[0]:
                    break
            with self.feed.accept()[0] as conn:
                msg = json.loads(conn.recv(65536))
                lag = time.time() - msg["last_data_sample_utc"]
                conn.send(b'{"ok":true}')
        records = self.events(1)
        rec, = [r for r in records if r["event"] == "burst"]
        self.assertEqual((rec["wid"], rec["interleaver"], rec["eom"], rec["end_reason"]),
                         (7, "short", True, "eom"))
        self.assertLess(rec["input_level_dbfs"], 0)
        self.assertLess(rec["evm_db"], 0)
        self.assertAlmostEqual(rec["carrier_offset_hz"], 0, delta=1)
        self.assertTrue(any(r["burst"] == msg["burst"] and "stream: decode" in r.get("line", "")
                            for r in records))
        self.assertEqual((records[-1]["wid"], records[-1]["interleaver"], records[-1]["eom"]),
                         (7, "short", True))
        self.assertIsNone(self.p.poll())
        self.assertGreaterEqual(lag, 0)
        self.assertLess(lag, 2.4)  # bench reply budget, docs/live-receive-plan.md 2.5
        self.assertEqual(base64.b64decode(msg["data_b64"]), expected)
        self.assertEqual((msg["radio"], msg["waveform"], msg["mode"], msg["rate"], msg["bf"]),
                         ("test", "110D", "D7S", 4800, 2304))
        self.assertTrue(msg["complete"])
        self.assertEqual(msg["modem_verdict"], "accepted")
        self.assertLess(msg["carrier_sample_utc"], msg["last_data_sample_utc"])


if __name__ == "__main__":
    unittest.main()
