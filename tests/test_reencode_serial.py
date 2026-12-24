#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""The 110D and Appendix C content check (third_party/m110-modem/test/rx/reencode_serial.py).

  python3 -I tests/test_reencode_serial.py [-v]          the tests
  python3 -I tests/test_reencode_serial.py --calibrate   the calibration table

No radio and no recordings: the repo's transmitters make every signal, numpy the channel, and the
repo's receivers decode it for the end-to-end counts. Build first; the programs are taken from
M110D_TX, M110D_RX, APPC_TX, APPC_RX, else build/bM/bin and build/dsp.

A "false real" is the verdict "real" on bytes that are not the ones sent. A "false content wrong"
is "NOT REAL" on the bytes that were sent. Both must be 0.
"""
import collections
import hashlib
import importlib.util
import json
import multiprocessing
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, hilbert, resample_poly, sosfilt

ROOT = Path(__file__).resolve().parents[1]
# REENCODE_SCRIPT: another copy of the check, to compare its verdicts with this one's
SCRIPT = Path(os.environ.get("REENCODE_SCRIPT") or ROOT / "third_party/m110-modem/test/rx/reencode_serial.py")
spec = importlib.util.spec_from_file_location("reencode_serial", SCRIPT)
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)
sys.path.insert(0, str(ROOT / "tools"))
import content_check  # noqa: E402


def program(env, default):
    return os.environ.get(env) or str(ROOT / default)


TX = {"110d": program("M110D_TX", "build/bM/bin/m110d_tx"), "appc": program("APPC_TX", "build/dsp/appc_tx")}
RX = {"110d": program("M110D_RX", "build/bM/bin/m110d_rx"), "appc": program("APPC_RX", "build/dsp/appc_rx")}
FS, LEAD = 9600, 0.5
INTERLEAVERS_D = ("ultra-short", "short", "medium", "long")
# SNR in 3 kHz (dB) near each mode's limit, AWGN. From this repo's simulator runs and the standards'
# performance tables in round figures; they only place the calibration points.
LIMIT_D = {0: -4, 2: 2, 4: 6, 6: 10, 7: 14, 8: 17, 10: 22, 12: 30, 13: 7}
LIMIT_C = {"3200": 11, "4800": 14, "6400": 17, "9600": 23, "12800": 28}


def all_modes():
    out = [("110d", f"WID{w} {il}") for w in range(14) for il in INTERLEAVERS_D if not (w == 0 and il == "ultra-short")]
    out += [("appc", r + il) for r in ("3200", "4800", "6400", "8000", "9600") for il in check.C_FRAMES]
    return out + [("appc", "12800US")]


def message(seed, n=120):
    return np.random.default_rng(seed).integers(0, 256, n, dtype=np.uint8).tobytes()


def transmit(waveform, mode, payload):
    """The transmitter's audio at FS."""
    with tempfile.TemporaryDirectory() as d:
        b, w = os.path.join(d, "p.bin"), os.path.join(d, "t.wav")
        Path(b).write_bytes(payload)
        if waveform == "110d":
            wid, il = mode.split()
            cmd = [TX[waveform], "--wid", wid[3:], "--interleaver", il, "--in", b, "--rate", str(FS), "-o", w]
        else:
            cmd = [TX[waveform], "--mode", mode, "--in", b, "--out", w, "--pad-s", "0"]
        subprocess.run(cmd, check=True, capture_output=True)
        sr, x = wavfile.read(w)
    assert sr == FS
    return x.astype(float) / 32768


def channel(x, seed, snr=None, fading=0.0, offset_hz=0.0, ppm=0.0, ssb=False, clip=0.0, mute=0.0, cut=0.0,
            gap=None):
    """8 kHz int16 audio: LEAD s before and 1 s after; two equal Rayleigh paths 2 ms apart with a
    Doppler spread of `fading` Hz (0: one steady path), a carrier offset, a clock error and white
    noise at `snr` dB in 3 kHz. ssb: a 300-2700 Hz receive filter. clip: hard limit at that many
    times the RMS. mute / cut: that many seconds in the middle of the burst set to zero / removed.
    gap: (kind, seconds, time in s): samples "removed", "inserted" (the ones before, again) or
    "zeroed" there."""
    rng = np.random.default_rng(seed)
    x = np.concatenate([np.zeros(int(LEAD * FS)), x, np.zeros(FS)])
    z = hilbert(x)
    if fading:
        delay = int(round(0.002 * FS))
        paths = []
        for d in (0, delay):
            f = np.fft.fftfreq(len(z), 1 / FS)
            shape = np.exp(-(f / (fading / 2)) ** 2 / 4)
            g = np.fft.ifft(np.fft.fft(rng.standard_normal(len(z)) + 1j * rng.standard_normal(len(z))) * shape)
            g /= np.sqrt(np.mean(np.abs(g) ** 2))
            paths.append(g * np.concatenate([np.zeros(d), z[:len(z) - d]]) / np.sqrt(2))
        z = paths[0] + paths[1]
    y = np.real(z * np.exp(2j * np.pi * offset_hz * np.arange(len(z)) / FS))
    if ppm:
        y = np.interp(np.arange(0, len(y) - 1, 1 + ppm * 1e-6), np.arange(len(y)), y)
    if snr is not None:
        power = np.mean(x[int(LEAD * FS):-FS] ** 2)
        y = y + rng.standard_normal(len(y)) * np.sqrt(power * 10 ** (-snr / 10) * (FS / 2) / 3000)
    if ssb:
        y = sosfilt(butter(6, (300, 2700), "bandpass", fs=FS, output="sos"), y)
    if clip:
        top = clip * np.sqrt(np.mean(y[int(LEAD * FS):-FS] ** 2))
        y = np.clip(y, -top, top)
    middle = len(y) // 2
    if mute:
        y[middle:middle + int(mute * FS)] = 0
    if cut:
        y = np.concatenate([y[:middle], y[middle + int(cut * FS):]])
    if gap:
        kind, n, at = gap[0], int(gap[1] * FS), int(gap[2] * FS)
        if kind == "zeroed":
            y[at:at + n] = 0
        else:
            y = np.concatenate([y[:at], y[at - n:at] if kind == "inserted" else y[:0],
                                y[at + n if kind == "removed" else at:]])
    y = resample_poly(y, 5, 6)
    y *= min(1.0, 0.9 / (np.max(np.abs(y)) + 1e-9))
    return np.round(y * 32767).astype("<i2")


def judge(waveform, mode, audio, payload, start=LEAD, offset_hz=0.0, variant=0, check=check):
    with tempfile.TemporaryDirectory() as d:
        w, b = os.path.join(d, "a.wav"), os.path.join(d, "p.bin")
        wavfile.write(w, 8000, audio)
        Path(b).write_bytes(payload)
        a = check.parser().parse_args([w, "--waveform", waveform, "--mode", mode, "--bytes", b, "--tx", TX[waveform],
                                       "--start", str(start), "--offset-hz", str(offset_hz), "--work", d,
                                       "--variant", str(variant)])
        try:
            return check.check(a, payload, d)
        except check.Unverifiable as e:
            return {"verdict": "NOT VERIFIABLE", "why": str(e), "blocks": []}


def flipped(payload, nbytes, mask=0xFF):
    b = bytearray(payload)
    for i in np.random.default_rng(nbytes).choice(len(b), nbytes, replace=False):
        b[i] ^= mask
    return bytes(b)


def other_mode(waveform, mode):
    if waveform == "110d":
        wid, il = mode.split()
        return f"{wid} {'medium' if il != 'medium' else 'short'}"
    rate = mode.rstrip("VSLMU")
    return rate + ("M" if mode[len(rate):] != "M" else "S")


def controls(waveform, mode, payload):
    """(name, mode, bytes) that are not what was sent."""
    wrong = [("one bit flipped", mode, flipped(payload, 1, 0x10)), ("8 bytes flipped", mode, flipped(payload, 8)),
            ("another message", mode, message(999, len(payload))), ("tail cut", mode, payload[:-24])]
    if not mode.startswith("12800"):  # one interleaver
        wrong.append(("wrong interleaver", other_mode(waveform, mode), payload))
    return wrong


def decode(waveform, audio):
    """What the repo's receiver delivers from the audio: (mode, bytes, start, offset, variant) or None."""
    with tempfile.TemporaryDirectory() as d:
        w = os.path.join(d, "a.wav")
        wavfile.write(w, 8000, audio)
        if waveform == "110d":
            with open(w, "rb") as f:
                out = subprocess.run([RX[waveform], "--stream"], stdin=f, capture_output=True, text=True).stdout
            kv = dict(line.split("=", 1) for line in out.split("\n\n")[0].splitlines() if "=" in line)
            if kv.get("payload") != "decoded" or kv.get("eom") != "1" or kv.get("wid_checksum") != "ok":
                return None
            data = kv["text"].encode("latin-1").decode("unicode_escape").encode("latin-1")
            return (f"WID{kv['wid']} {kv['interleaver']}", data, float(kv.get("stream_start_s", LEAD)),
                    float(kv["freq_offset_hz"]), 0)
        out = subprocess.run([RX[waveform], "--out-dir", d, w], capture_output=True, text=True).stdout
        for line in out.splitlines():
            r = json.loads(line) if line.startswith("{") else {}
            if r.get("payload_file"):
                p = Path(r["payload_file"])
                data = (p if p.is_absolute() else Path(d) / p).read_bytes()
                return r["mode"], data, r["start_s"], r["freq_offset_hz"], r.get("variant", 0)
    return None


class Check(unittest.TestCase):
    def verdict(self, waveform, mode, audio, payload, **kw):
        return judge(waveform, mode, audio, payload, **kw)

    def test_clean_every_mode_is_real(self):
        with multiprocessing.Pool() as pool:
            got = pool.map(clean_case, all_modes())
        self.assertEqual([g for g in got if g[1] != "real"], [])

    def test_wrong_content_is_never_real(self):
        payload = message(3, 160)
        for waveform, mode in (("110d", "WID6 short"), ("110d", "WID2 short"), ("110d", "WID8 short"),
                               ("appc", "3200S"), ("appc", "9600S")):
            audio = channel(transmit(waveform, mode, payload), 5, snr=40, offset_hz=3.0, ppm=20)
            right = self.verdict(waveform, mode, audio, payload, offset_hz=3.0)
            self.assertEqual(right["verdict"], "real", (mode, right))
            for name, m, data in controls(waveform, mode, payload):
                with self.subTest(mode=mode, control=name):
                    got = self.verdict(waveform, m, audio, data, offset_hz=3.0)
                    self.assertNotEqual(got["verdict"], "real", got)
                    # a QAM mode has only the far-off rule: another message need only never be real
                    qam = mode.startswith(("WID8", "9600"))
                    if name in ("one bit flipped", "8 bytes flipped") or (name == "another message" and not qam):
                        self.assertEqual(got["verdict"], "NOT REAL", got)

    def test_wid0_wrong_bytes_are_never_real(self):
        payload = message(4, 24)
        audio = channel(transmit("110d", "WID0 short", payload), 6, snr=30)
        for name, m, data in controls("110d", "WID0 short", payload):
            if name == "tail cut":  # as long as the message
                continue
            with self.subTest(control=name):
                self.assertNotEqual(self.verdict("110d", m, audio, data)["verdict"], "real")

    def test_judging_in_chunks_changes_nothing(self):
        payload = message(13, 100)
        for mode in ("WID0 short", "WID8 short"):
            audio = channel(transmit("110d", mode, payload), 14, snr=25)
            whole = judge("110d", mode, audio, payload)
            usual, check.CHUNK = check.CHUNK, 97
            try:
                self.assertEqual(judge("110d", mode, audio, payload)["blocks"], whole["blocks"], mode)
            finally:
                check.CHUNK = usual

    def test_right_bytes_on_damaged_audio_are_not_wrong(self):
        for waveform, mode, size, kw in (("110d", "WID2 medium", 280, {"cut": 0.04}),
                                         ("appc", "9600S", 3000, {"clip": 1.0})):
            payload = message(15, size)
            audio = channel(transmit(waveform, mode, payload), 16, snr=30, **kw)
            with self.subTest(mode=mode, **kw):
                got = self.verdict(waveform, mode, audio, payload)
                self.assertNotEqual(got["verdict"], "NOT REAL", got)

    def test_far_off_symbols_in_one_place_are_damage(self):
        self.assertFalse(check.clustered([], 768))
        self.assertFalse(check.clustered([5], 768))
        self.assertTrue(check.clustered([270, 271], 768))
        self.assertFalse(check.clustered([3, 700], 768))
        # a block of one frame: spread symbols stay wrong, only a tight group is damage
        self.assertFalse(check.clustered([10, 120, 230], 256))
        self.assertFalse(check.clustered([10, 30], 256))
        self.assertTrue(check.clustered([100, 101, 102, 103], 256))
        # many symbols over most of a block are no cluster
        self.assertFalse(check.clustered(list(range(0, 900, 2)), 1000))
        for mode, snr, seconds in (("WID1 short", 0, 0.04), ("WID2 medium", 2, 0.08)):
            payload = message(6001, max(28, 3 * block_bytes("110d", mode) - 8))
            audio = channel(transmit("110d", mode, payload), 7001, snr=snr + 12, cut=seconds)
            with self.subTest(mode=mode):
                got = self.verdict("110d", mode, audio, payload)
                self.assertNotEqual(got["verdict"], "NOT REAL", got)

    def test_noise_is_neither_real_nor_wrong(self):
        payload = message(5)
        noise = np.round(np.random.default_rng(8).standard_normal(8000 * 6) * 3000).astype("<i2")
        for waveform, mode in (("110d", "WID6 short"), ("appc", "3200S"), ("110d", "WID0 short")):
            with self.subTest(mode=mode):
                self.assertEqual(self.verdict(waveform, mode, noise, payload[:24])["verdict"], "NOT VERIFIABLE")

    def test_weak_signal_is_not_real(self):
        payload = message(6)
        for waveform, mode, snr in (("110d", "WID6 short", 8), ("appc", "3200S", 8), ("110d", "WID8 short", 16)):
            audio = channel(transmit(waveform, mode, payload), 9, snr=snr)
            with self.subTest(mode=mode):
                self.assertEqual(self.verdict(waveform, mode, audio, payload)["verdict"], "NOT VERIFIABLE")

    def test_receiver_bytes_end_to_end(self):
        payload = message(7)
        for waveform, mode in (("110d", "WID6 short"), ("appc", "3200S")):
            audio = channel(transmit(waveform, mode, payload), 10, snr=30, offset_hz=4.0)
            got = decode(waveform, audio)
            self.assertIsNotNone(got, mode)
            m, data, start, offset, variant = got
            self.assertEqual(data, payload)
            r = self.verdict(waveform, m, audio, data, start=start, offset_hz=offset, variant=variant)
            self.assertEqual(r["verdict"], "real", r)


class Record(unittest.TestCase):
    """serial_content_check's record: the names the 110A check uses."""

    def run_check(self, script):
        with tempfile.TemporaryDirectory() as d:
            Path(d, "reencode_serial.py").write_text(script)
            Path(d, "m110d_tx").write_text("#!/bin/sh\n")
            Path(d, "m110d_tx").chmod(0o700)
            return content_check.serial_content_check({"bin-dir": d}, np.zeros(8000, "<i2"), "110D",
                                                      {"mode": "WID6 short", "start_s": 0.1}, b"abc")

    def test_the_real_script_reports_what_it_read(self):
        payload = message(11)
        audio = channel(transmit("110d", "WID6 short", payload), 12, snr=40)
        with tempfile.TemporaryDirectory() as d:
            Path(d, "reencode_serial.py").symlink_to(SCRIPT)
            Path(d, "m110d_tx").symlink_to(TX["110d"])
            got = content_check.serial_content_check({"bin-dir": d}, audio, "110D",
                                                     {"mode": "WID6 short", "start_s": LEAD}, payload)
        self.assertEqual((got["verdict"], got["exit"], got["report_bytes"], got["report_sha256_prefix"],
                          got["payload_bytes"], got["verified_bytes"]),
                         ("content ok", 0, len(payload), hashlib.sha256(payload).hexdigest()[:12],
                          len(payload), len(payload)), got)
        self.assertEqual([b["block"] for b in got["blocks"]], list(range(1, len(got["blocks"]) + 1)))
        self.assertTrue(got["blocks"] and all(b["verdict"] for b in got["blocks"]))

    def test_another_digest_is_a_failed_check(self):
        report = {"exit": 0, "verdict": "real", "why": "", "blocks": [], "report_bytes": 3,
                  "report_sha256_prefix": hashlib.sha256(b"abc").hexdigest()[:12]}
        ok = self.run_check("print(%r)\n" % json.dumps(report))
        self.assertEqual((ok["verdict"], ok["verified_bytes"]), ("content ok", 3))
        for change in ({"report_sha256_prefix": "0" * 12}, {"report_bytes": 2}):
            with self.subTest(change=change):
                got = self.run_check("print(%r)\n" % json.dumps({**report, **change}))
                self.assertEqual(got["verdict"], "not checked", got)
                self.assertTrue(got["why"].startswith(content_check.CHECK_FAILED), got)


def clean_case(case):
    waveform, mode = case
    payload = message(1, 48)
    r = judge(waveform, mode, channel(transmit(waveform, mode, payload), 1), payload)
    return mode, r["verdict"], r["why"]


# ---- calibration --------------------------------------------------------------------------------

def conditions(limit):
    return [("clean", {}), ("AWGN high (+12 dB)", {"snr": limit + 12}), ("AWGN limit +4 dB", {"snr": limit + 4}),
            ("AWGN limit", {"snr": limit}), ("AWGN limit -3 dB", {"snr": limit - 3}),
            ("2-path 0.1 Hz, high", {"snr": limit + 15, "fading": 0.1}),
            ("2-path 1 Hz, high", {"snr": limit + 15, "fading": 1.0}),
            ("2-path 1 Hz, limit +3 dB", {"snr": limit + 3, "fading": 1.0}),
            ("offset + clock, high", {"snr": limit + 12, "offset_hz": 20.0, "ppm": 50})]


TRIALS = 3


def calibration_case(case):
    """Counts for one mode, condition and trial: the sent bytes, the controls, and what the
    receiver itself delivered."""
    waveform, mode, name, kw, trial = case
    payload = message(100 + trial, 24 if mode.startswith("WID0") else 160)
    audio = channel(transmit(waveform, mode, payload), 200 + trial, **kw)
    off = kw.get("offset_hz", 0.0)
    rows = []

    def add(kind, m, data, right, **more):
        r = judge(waveform, m, audio, data, **{"offset_hz": off, **more})
        rows.append((name, kind, right, r["verdict"], mode))

    add("sent bytes", mode, payload, True)
    for kind, m, data in controls(waveform, mode, payload):
        if mode.startswith("WID0") and kind == "tail cut":
            continue
        add("wrong: " + kind, m, data, False)
    got = decode(waveform, audio)
    if got:
        m, data, start, offset, variant = got
        right = data == payload
        add("receiver right" if right else "receiver WRONG", m, data, right and m == mode, start=start,
            offset_hz=offset, variant=variant)
    return rows


def noise_case(case):
    waveform, mode, trial = case
    noise = np.round(np.random.default_rng(300 + trial).standard_normal(8000 * 8) * 3000).astype("<i2")
    r = judge(waveform, mode, noise, message(trial, 24 if mode.startswith("WID0") else 160))
    return [("noise only", "wrong: noise", False, r["verdict"], mode)]


# ---- the second set: modes and impairments the rules were not tuned on, on new seeds -------------

LIMIT2 = [("110d", f"WID{w} short", snr) for w, snr in {1: 0, 3: 4, 5: 8, 9: 19, 11: 26}.items()]
LIMIT2 += [("appc", "8000S", 20)]
LIMIT2 += [("110d", f"WID{w} {il}", snr) for w, snr in ((2, 2), (6, 10), (8, 17)) for il in ("medium", "long")]
LIMIT2 += [("appc", r + il, snr) for r, snr in (("3200", 11), ("9600", 23)) for il in ("M", "L")]
# input bits per interleaver block (appd_tables.h; Appendix C: rate x 0.12 s x frames)
_ROWS = re.findall(r"^\s*\{(\{\d+, \d+, \d+, \d+\}(?:, \{\d+, \d+, \d+, \d+\}){3})\},",
                   (ROOT / "third_party/m110-modem/src/m110d/appd_tables.h").read_text(), re.M)
D_BLOCK = {(wid, il): int(re.findall(r"\{(\d+), (\d+), (\d+),", row)[i][2])
           for wid, row in enumerate(_ROWS) for i, il in enumerate(INTERLEAVERS_D)}
assert len(_ROWS) == 14
TRIALS2 = 2


def block_bytes(waveform, mode):
    if waveform == "110d":
        wid, il = mode.split()
        return D_BLOCK[int(wid[3:]), il] // 8
    rate = mode.rstrip("VSLMU")
    return int(rate) * 12 * check.C_FRAMES[mode[len(rate):]] // 800


def conditions2(limit):
    return [("2: AWGN high (+12 dB)", {"snr": limit + 12}), ("2: AWGN limit +4 dB", {"snr": limit + 4}),
            ("2: AWGN limit", {"snr": limit}), ("2: 2-path 1 Hz, high", {"snr": limit + 15, "fading": 1.0}),
            ("2: 2-path 1 Hz, limit +3 dB", {"snr": limit + 3, "fading": 1.0}),
            ("2: SSB 300-2700 Hz, high", {"snr": limit + 15, "ssb": True}),
            ("2: clipped at 1.0 RMS, high", {"snr": limit + 15, "clip": 1.0}),
            ("2: 100 ms muted, high", {"snr": limit + 12, "mute": 0.1}),
            ("2: 40 ms removed, high", {"snr": limit + 12, "cut": 0.04})]


def conditions3(limit):
    """Damaged audio, other lengths and depths than the second set's."""
    return [("3: SSB 300-2700 Hz, high", {"snr": limit + 15, "ssb": True}),
            ("3: clipped at 0.8 RMS, high", {"snr": limit + 15, "clip": 0.8}),
            ("3: clipped at 1.4 RMS, high", {"snr": limit + 15, "clip": 1.4}),
            ("3: 40 ms muted, high", {"snr": limit + 12, "mute": 0.04}),
            ("3: 20 ms removed, high", {"snr": limit + 12, "cut": 0.02}),
            ("3: 40 ms removed, high", {"snr": limit + 12, "cut": 0.04}),
            ("3: 80 ms removed, high", {"snr": limit + 12, "cut": 0.08})]


# ---- the hold-out: run once, on the frozen check, by a commit that says [holdout] -----------------

HOLD_MODES = [("110d", "WID2 short", 2), ("110d", "WID2 medium", 2), ("110d", "WID6 short", 10),
              ("appc", "3200S", 11), ("110d", "WID8 short", 17), ("appc", "9600S", 23), ("110d", "WID0 short", -4)]
HOLD_UNDAMAGED = HOLD_MODES + [("110d", "WID6 ultra-short", 10), ("110d", "WID12 short", 30), ("appc", "3200US", 11)]


def holdout_cases():
    """(waveform, mode, condition, channel arguments, gap as (kind, seconds, share of the data) or
    None, trial). Conditions named "4:" damage the audio, "4u:" do not."""
    cases = []
    for waveform, mode, limit in HOLD_MODES:
        high = {"snr": limit + 14}
        for kind in ("removed", "inserted", "zeroed"):
            for ms in (5, 20, 40, 100, 300):
                for share in (0.08, 0.5, 0.92):
                    cases.append((waveform, mode, f"4: {kind} {ms} ms", high, (kind, ms / 1000, share), 0))
        for level in (0.8, 1.0, 1.4):
            cases.append((waveform, mode, f"4: clipped {level} RMS", {**high, "clip": level}, None, 0))
        for i, (kind, ms) in enumerate((k, m) for k in ("removed", "inserted", "zeroed") for m in (5, 20, 40, 100, 300)):
            cases.append((waveform, mode, "4: gap + clipping + 1 Hz fading",
                          {"snr": limit + 15, "clip": (0.8, 1.0, 1.4)[i % 3], "fading": 1.0},
                          (kind, ms / 1000, 0.5), 1))
    for waveform, mode, limit in HOLD_UNDAMAGED:
        for name, kw in (("clean", {}), ("AWGN high", {"snr": limit + 12}), ("AWGN limit +4 dB", {"snr": limit + 4}),
                         ("2-path 1 Hz", {"snr": limit + 15, "fading": 1.0}),
                         ("SSB passband", {"snr": limit + 15, "ssb": True}),
                         ("offset + clock", {"snr": limit + 12, "offset_hz": -15.0, "ppm": -40})):
            cases += [(waveform, mode, "4u: " + name, kw, None, t) for t in range(3)]
    return cases


def holdout_case(numbered):
    number, (waveform, mode, name, kw, gap, trial) = numbered
    seed = 90000 + 3 * number
    payload = message(seed, max(28, 3 * block_bytes(waveform, mode) - 8))
    x = transmit(waveform, mode, payload)
    if gap:
        data_from = (1856 if waveform == "110d" else 287) / 2400  # the preamble, s
        kw = {**kw, "gap": (gap[0], gap[1], LEAD + data_from + gap[2] * (len(x) / FS - data_from))}
    audio = channel(x, seed + 1, **kw)
    off = kw.get("offset_hz", 0.0)
    rows = []
    for kind, data, right in (("sent bytes", payload, True),
                              ("wrong: one bit", flipped_at(payload, len(payload) // 2, 4), False),
                              ("wrong: another message", message(seed + 2, len(payload)), False)):
        r = judge(waveform, mode, audio, data, offset_hz=off)
        rows.append((name, kind, right, r["verdict"], mode))
        if right and r["verdict"] == "NOT REAL":
            print("FALSEWRONG", number, name, mode, gap,
                  [(b["block"], b["far_data"], b.get("far_at", [])[:8], b.get("data_only"))
                   for b in r["blocks"] if b["verdict"] == "NOT REAL"], flush=True)
    return rows


def gap_case(case):
    """As calibration_case, over three blocks, with one bit flipped in the first, middle and last."""
    waveform, mode, name, kw, trial = case
    per = block_bytes(waveform, mode)
    base = 5000 if name.startswith("3:") else 0
    payload = message(base + 1000 + trial, max(28, 3 * per - 8))
    audio = channel(transmit(waveform, mode, payload), base + 2000 + trial, **kw)
    rows = []

    def add(kind, m, data, right, **more):
        r = judge(waveform, m, audio, data, **more)
        rows.append((name, kind, right, r["verdict"], mode))
        if right and r["verdict"] == "NOT REAL":
            bad = [b for b in r["blocks"] if b["verdict"] == "NOT REAL"]
            print("FALSEWRONG", name, mode, kind, len(bad), "of", len(r["blocks"]), bad[:3], flush=True)

    add("sent bytes", mode, payload, True)
    for where, at in (("first", per // 2), ("middle", per + per // 2), ("last", len(payload) - 3)):
        bad = bytearray(payload)
        bad[min(at, len(payload) - 3)] ^= 1 << trial
        add(f"wrong: one bit, {where} block", mode, bytes(bad), False)
    add("wrong: another message", mode, message(3000 + trial, len(payload)), False)
    add("wrong: tail cut", mode, payload[:-24], False)
    add("wrong: wrong interleaver", other_mode(waveform, mode), payload, False)
    got = decode(waveform, audio)
    if got:
        m, data, start, offset, variant = got
        right = data == payload
        add("receiver right" if right else "receiver WRONG", m, data, right and m == mode, start=start,
            offset_hz=offset, variant=variant)
    return rows


def run_set(which, part, parts):
    """The rows of one shard of a calibration set (4: the hold-out)."""
    if which == 4:
        with multiprocessing.Pool() as pool:
            return [r for rs in pool.map(holdout_case, list(enumerate(holdout_cases()))[part::parts], chunksize=1)
                    for r in rs]
    if which == 1:
        modes = [("110d", f"WID{w} short", snr) for w, snr in LIMIT_D.items()]
        modes += [("appc", r + ("US" if r == "12800" else "S"), snr) for r, snr in LIMIT_C.items()]
        cases = [(w, m, name, kw, t) for w, m, snr in modes for name, kw in conditions(snr) for t in range(TRIALS)]
        one, noise = calibration_case, [(w, m, t) for w, m, _ in modes for t in range(TRIALS)]
    else:
        conditions_of = conditions2 if which == 2 else conditions3
        cases = [(w, m, name, kw, t) for w, m, snr in LIMIT2 for name, kw in conditions_of(snr) for t in range(TRIALS2)]
        one, noise = gap_case, []
    with multiprocessing.Pool() as pool:
        rows = [r for rs in pool.map(one, cases[part::parts], chunksize=1) for r in rs]
        rows += [r for rs in pool.map(noise_case, noise[part::parts]) for r in rs]
    return rows


# ---- what the narrowed rule no longer calls wrong ------------------------------------------------

LIMIT_ALL_D = {1: 0, 2: 2, 3: 4, 4: 6, 5: 8, 6: 10, 7: 14, 8: 17, 9: 19, 10: 22, 11: 26, 12: 30, 13: 7}
LIMIT_ALL_C = {"3200": 11, "4800": 14, "6400": 17, "8000": 20, "9600": 23, "12800": 28}
MODULATION = {**{f"WID{w}": m for w, m in enumerate(("Walsh", *["BPSK"] * 5, "QPSK", "8PSK", "16QAM", "32QAM", "64QAM",
                                                    "64QAM", "256QAM", "QPSK"))},
              "3200": "QPSK", "4800": "8PSK", "6400": "16QAM", "8000": "32QAM", "9600": "64QAM", "12800": "64QAM"}


def modulation(mode):
    return MODULATION[mode.split()[0] if mode.startswith("WID") else mode.rstrip("VSLMU")]


def loss_case(case):
    """One mode and condition: every wrong-byte control judged by the old check and by this one."""
    waveform, mode, name, kw = case
    per = block_bytes(waveform, mode)
    payload = message(7000, max(28, 3 * per - 8))
    audio = channel(transmit(waveform, mode, payload), 7001, **kw)
    wrong = [(f"one bit, {w}", mode, flipped_at(payload, at, 2))
             for w, at in (("first", per // 2), ("middle", per + per // 2), ("last", len(payload) - 3))]
    wrong += [("another message", mode, message(7002, len(payload))), ("tail cut", mode, payload[:-24])]
    if not mode.startswith("12800"):
        wrong.append(("wrong interleaver", other_mode(waveform, mode), payload))
    rows = []
    for kind, m, data in wrong:
        before = judge(waveform, m, audio, data, check=old)
        now = judge(waveform, m, audio, data)
        rows.append((modulation(mode), mode, name, kind, before["verdict"], now["verdict"],
                     any(b.get("slipped") for b in now["blocks"]), any(b.get("clustered") for b in now["blocks"])))
    return rows


def flipped_at(payload, at, mask):
    b = bytearray(payload)
    b[min(at, len(b) - 3)] ^= mask
    return bytes(b)


def loss(part, parts):
    global old
    spec_old = importlib.util.spec_from_file_location("reencode_old", os.environ["REENCODE_OLD"])
    old = importlib.util.module_from_spec(spec_old)
    spec_old.loader.exec_module(old)
    modes = [("110d", f"WID{w} {il}", s) for w, s in LIMIT_ALL_D.items() for il in ("ultra-short", "short")]
    modes += [("110d", f"WID{w} medium", LIMIT_ALL_D[w]) for w in (2, 6)]
    modes += [("appc", r + il, s) for r, s in LIMIT_ALL_C.items() for il in ("US", "VS", "S")
              if r != "12800" or il == "US"]
    modes += [("appc", "3200M", 11)]
    cases = [(w, m, name, kw) for w, m, snr in modes
             for name, kw in (("high", {"snr": snr + 12}), ("limit +4", {"snr": snr + 4}),
                              ("2-path 1 Hz", {"snr": snr + 15, "fading": 1.0}))]
    with multiprocessing.Pool() as pool:  # fork: the workers inherit old
        return [r for rs in pool.map(loss_case, cases[part::parts], chunksize=1) for r in rs]


def loss_report(rows):
    print(f"{'modulation':10} {'wrong':>6} {'real':>5} {'NOT REAL before':>16} {'NOT REAL now':>13} "
          f"{'NOT REAL -> UNVERIFIED':>23}")
    order = ("Walsh", "BPSK", "QPSK", "8PSK", "16QAM", "32QAM", "64QAM", "256QAM")
    short = ("ultra-short", "US")
    for m, r in [(m, [x for x in rows if x[0] == m and x[1].endswith(short) == us])
                 for us in (False, True) for m in order] + [("all", rows)]:
        if r and m != "all" and r[0][1].endswith(short):
            m += " (US)"
        print(f"{m:10} {len(r):6} {sum(x[5] == 'real' for x in r):5} {sum(x[4] == 'NOT REAL' for x in r):16} "
              f"{sum(x[5] == 'NOT REAL' for x in r):13} "
              f"{sum(x[4] == 'NOT REAL' and x[5] == 'NOT VERIFIABLE' for x in r):23}")
    print(f"\n{'PSK interleaver':16} {'wrong':>6} {'kept from NOT REAL by ELSEWHERE':>33}")
    for name, test in (("ultra-short", lambda m: m.endswith(("ultra-short", "US"))),
                       ("short, very short", lambda m: m.endswith((" short", "VS")) or (m.endswith("S") and not m.endswith(("US", "VS")))),
                       ("medium", lambda m: m.endswith(("medium", "M")))):
        r = [x for x in rows if x[0] in ("BPSK", "QPSK", "8PSK") and test(x[1])]
        print(f"{name:16} {len(r):6} {sum(x[6] for x in r):33}")
    held = [x for x in rows if x[7] and x[5] == "NOT VERIFIABLE"]
    print(f"\nheld back from NOT REAL with a clustered block: {len(held)} of {len(rows)}, "
          f"ultra-short {sum(x[1].endswith(short) for x in held)}")
    for x in held:
        print("  clustered:", x[1], x[2], x[3])
    for x in rows:
        if x[6]:
            print("  slipped:", x[1], x[2], x[3], x[5])
    return int(any(x[5] == "real" for x in rows))


def report(rows):
    table = collections.defaultdict(collections.Counter)
    for name, kind, right, verdict, _ in rows:
        table[(name, "sent" if right else "wrong")][verdict] += 1
    print(f"{'condition':28} {'bytes':6} {'n':>5} {'real':>5} {'NOT REAL':>9} {'NOT VERIFIABLE':>15}")
    for (name, which), c in table.items():
        print(f"{name:28} {which:6} {sum(c.values()):5} {c['real']:5} {c['NOT REAL']:9} {c['NOT VERIFIABLE']:15}")
    kinds = collections.defaultdict(collections.Counter)
    for name, kind, right, verdict, _ in rows:
        kinds[kind][verdict] += 1
    print(f"\n{'bytes':28} {'n':>5} {'real':>5} {'NOT REAL':>9} {'NOT VERIFIABLE':>15}")
    for kind, c in kinds.items():
        print(f"{kind:28} {sum(c.values()):5} {c['real']:5} {c['NOT REAL']:9} {c['NOT VERIFIABLE']:15}")
    false_real = [r for r in rows if not r[2] and r[3] == "real"]
    false_wrong = [r for r in rows if r[2] and r[3] == "NOT REAL"]
    n_wrong, n_right = sum(not r[2] for r in rows), sum(r[2] for r in rows)
    print(f"\nfalse real: {len(false_real)} of {n_wrong}; false content wrong: {len(false_wrong)} of {n_right}")
    for r in false_real + false_wrong:
        print("  ", r)
    return 1 if false_real or false_wrong else 0


if __name__ == "__main__":
    if "--calibrate" in sys.argv:  # --calibrate SET PART PARTS OUT.json
        which, part, parts, out = sys.argv[sys.argv.index("--calibrate") + 1:][:4]
        Path(out).write_text(json.dumps(run_set(int(which), int(part), int(parts))))
        sys.exit(0)
    if "--loss" in sys.argv:  # --loss PART PARTS OUT.json, with REENCODE_OLD the script to compare with
        part, parts, out = sys.argv[sys.argv.index("--loss") + 1:][:3]
        Path(out).write_text(json.dumps(loss(int(part), int(parts))))
        sys.exit(0)
    if "--loss-report" in sys.argv:
        sys.exit(loss_report([r for f in sys.argv[sys.argv.index("--loss-report") + 1:]
                              for r in json.loads(Path(f).read_text())]))
    if "--diagnose" in sys.argv:  # the right bytes of the damaged-audio cases that read NOT REAL
        for w, m, snr in LIMIT2:
            if m not in ("WID1 short", "WID2 medium", "WID2 long"):
                continue
            for name, kw in conditions3(snr):
                if "removed" not in name:
                    continue
                for t in range(TRIALS2):
                    payload = message(6000 + t, max(28, 3 * block_bytes(w, m) - 8))
                    audio = channel(transmit(w, m, payload), 7000 + t, **kw)
                    r = judge(w, m, audio, payload)
                    cut = (len(audio) / 8000 + kw["cut"]) / 2
                    for b in r["blocks"]:
                        if b["verdict"] == "NOT REAL":
                            print(m, name, t, "cut at", round(cut, 3), "s;", {k: b.get(k) for k in (
                                "block", "data", "far_data", "far_at", "far_s", "block_s", "p")}, flush=True)
        sys.exit(0)
    if "--report" in sys.argv:  # --report FILE.json ...
        sys.exit(report([tuple(r) for f in sys.argv[sys.argv.index("--report") + 1:] for r in json.loads(Path(f).read_text())]))
    unittest.main()
