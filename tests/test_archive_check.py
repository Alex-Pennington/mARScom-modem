# SPDX-License-Identifier: GPL-3.0-or-later
"""Strict archive checking against the real m110a_rx and modem_tx_wav."""
import argparse
import contextlib
import hashlib
import importlib.util
import io
import os
import re
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import numpy as np
from scipy.io import wavfile
from scipy.signal import hilbert

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import content_check as check
import modem_build
import recording

SCRIPT = ROOT / "third_party/m110-modem/test/rx/reencode_check.py"
spec = importlib.util.spec_from_file_location("check_script", SCRIPT)
script = importlib.util.module_from_spec(spec)
spec.loader.exec_module(script)


def end_line(block, word="real"):
    """The check's verdict on the last data bits of a message that ends with a block."""
    return f"  last bits check (block {block}): odds of another ending of the bytes 1e-8.1 (real at 1e-06 or under); verdict {word}"


# What the standard fixes per mode: coded bits a symbol and interleaver columns. The transmitter is the
# real modem_tx_wav; these only state the block size independently of the check's own layout.
SHAPE = {"150S": (1, 18), "150L": (1, 144), "300S": (1, 18), "300L": (1, 144), "600S": (1, 18), "600L": (1, 144),
         "1200S": (2, 36), "1200L": (2, 288), "2400S": (3, 72), "2400L": (3, 576)}
# MIL-STD-188-110 constants per rate, independent of the check under test: data and probe symbols a
# frame, and the repeats of each coded bit (150 and 300 bps).
STD_FRAME = {"150": (20, 20), "300": (20, 20), "600": (20, 20), "1200": (20, 20), "2400": (32, 16)}
STD_REPEAT = {"150": 4, "300": 2, "600": 1, "1200": 1, "2400": 1}
LEAD_S = 0.5  # silence modem_tx_wav puts before the signal, as reencode_check's tx_symbols asks for it

RX_BIN = TX_BIN = None   # set by setUpModule: the real programs of tests/modem_build.py


def setUpModule():
    """The real m110a_rx and modem_tx_wav, and the recordings made from them: built from this checkout, or
    the CONF_BUILD build when it is stamped for this commit. A failure to get either fails the run."""
    global RX_BIN, TX_BIN
    build = modem_build.ensure(["m110a_rx", "modem_tx_wav"], recordings=True)
    RX_BIN, TX_BIN = build.program("m110a_rx"), build.program("modem_tx_wav")


def transmit(mode, payload, work):
    """modem_tx_wav's audio of payload at 48 kHz, floats of full scale: the real transmitter."""
    src, wav = os.path.join(work, "payload.bin"), os.path.join(work, "tx.wav")
    Path(src).write_bytes(payload)
    subprocess.run([str(TX_BIN), "--mode", mode, "--lead", str(LEAD_S), "--tail", "0.5", src, wav],
                   check=True, capture_output=True)
    fs, x = wavfile.read(wav)
    assert fs == script.FS, fs
    return x.astype(float) / 32768.0


def gap(x, at, symbols):
    """A channel that holds the signal `symbols` symbols at sample `at`: the carrier runs on through the gap."""
    z = hilbert(x)
    turn = np.exp(2j * np.pi * script.FC * symbols * script.SPS / script.FS)
    return np.real(np.concatenate([z[:at], np.zeros(symbols * script.SPS), z[at:] * turn]))


def real_keep(work, mode, sent, blocks, claim=None):
    """frame_agreement's symbols (what last_bits_check reads) for the real transmitter's audio of `sent` heard
    clean, re-encoded as the real transmitter does `claim` (default: sent)."""
    rate = mode[:-1]
    u, k = STD_FRAME[rate]
    _, fpb = script.block_layout(mode)
    tb = script.tx_symbols(str(TX_BIN), mode, sent, work)
    t0 = script.find_data_start(tb, 0, len(tb) - 1, u, k)[1]
    if claim is None or claim == sent:
        tc, tc0 = tb, t0
    else:
        tc = script.tx_symbols(str(TX_BIN), mode, claim, work)
        tc0 = script.find_data_start(tc, 0, len(tc) - 1, u, k)[1]
    nf = blocks * fpb
    off = script.track(tb, t0, u, k, nf)
    assert len(off) >= nf, (mode, len(off), nf)
    keep = {}
    script.frame_agreement(tb, t0, tc, tc0, rate, nf, off[:nf], soft=True, fpb=fpb, keep=keep)
    return keep


def flipped(payload, *bits):
    out = bytearray(payload)
    for b in bits:
        out[b // 8] ^= 1 << b % 8
    return bytes(out)


class Bins(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name)
        self.conf = {"bin-dir": tmp.name, "require-pass-reports": True}
        self.audio = np.zeros(8000, dtype="<i2")
        for src in (RX_BIN, TX_BIN):
            (self.work / src.name).symlink_to(src)


class ArchiveCheck(Bins):
    def test_child_exit_wins_over_stdout(self):
        # The real receiver over silence decodes nothing and exits 1.
        args = (str(RX_BIN), self.audio, 8000, 0, self.work)
        self.assertIsInstance(script.decode(*args)[0], str)
        with self.assertRaises(subprocess.CalledProcessError):
            script.decode(*args, dump=True, require_success=True)
        # The flag also reaches the actual CLI and through it the nested call.
        (self.work / "reencode_check.py").symlink_to(SCRIPT)
        code, failed, _ = check.run_content_check(self.conf, self.audio, 0, 1, 0)
        self.assertNotEqual(code, 0)
        self.assertTrue(failed)

    def on_air(self, mode, sent, frames, claims, eom=0, silence=0, symbols=0, late=None):
        """The real check over the real transmitter's signal of `sent`, cut after `frames` frames and `symbols`
        symbols more and then `silence` s, decoded by the real m110a_rx: content_check's result for each payload
        of claims (the check judges those bytes against the signal). late: (frame, symbols), the grid moves that
        many symbols later at that frame (a gap in the channel)."""
        rate = mode[:-1]
        u, k = STD_FRAME[rate]
        data_at = int((LEAD_S + (4.8 if mode.endswith("L") else 0.6)) * script.FS)  # the first frame, as the check finds it
        x = transmit(mode, sent, str(self.work))
        if late:
            x = gap(x, data_at + late[0] * (u + k) * script.SPS, late[1])
        heard = np.append(x[:data_at + (frames * (u + k) + symbols) * script.SPS], np.zeros(silence * script.FS))
        results = []
        for claim in claims:
            (self.work / "claim.bin").write_bytes(claim)
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                script.check(argparse.Namespace(rx=str(RX_BIN), tx=str(TX_BIN), offset_hz=0.0, bytes=str(self.work / "claim.bin"),
                                                capture="cut.wav", frames_json=None, require_rx_success=False),
                             heard, script.FS, str(self.work))
            start = re.search(r" start (\S+) s ", out.getvalue())
            self.assertIsNotNone(start, out.getvalue())
            self.conf["require-pass-reports"] = True
            # The report the real check printed, handed to content_check as the nested check's output.
            (self.work / "reencode_check.py").write_text("print(" + repr(out.getvalue()) + ")\n")
            results.append(check.content_check(self.conf, self.audio, {"start_s": float(start.group(1)), "mode": mode, "eom": eom},
                                               claim, 0, 1))
        return results

    def test_a_line_is_a_real_interleaver_block(self):
        # 40 blocks of 600S whose audio ends with the last one. The check has 1439 of the 1440 frames; at
        # 1439 // 40 frames a line it stopped at frame 1399, before block 40 (1404-1439) began.
        sent = np.random.default_rng(96).bytes(40 * 45)
        exact, wrong = self.on_air("600S", sent, 1440, (sent, flipped(sent, 8 * 1770 + 3)))
        self.assertTrue(check.is_real(exact), exact)
        self.assertEqual(wrong["verdict"], "content wrong", wrong)
        self.assertEqual(wrong["why"], "window check NOT REAL in block 40")

    def test_a_block_the_signal_ends_in_is_not_judged(self):
        sent = np.random.default_rng(97).bytes(3 * 45)
        short, = self.on_air("600S", sent, 103, (sent,))
        self.assertEqual((short["verdict"], short["why"]),
                         (check.CONTENT_UNVERIFIABLE, "window check NOT VERIFIABLE in block 3"), short)
        self.assertEqual(short["verified_bytes"], 89)

    def test_a_block_is_judged_once_the_audio_holds_the_frames_it_reads(self):
        # The window check reads all but a block's last 2 frames, and a symbol 10 symbols of audio after it
        # (matched filter 6, equalizer 4). Cut 12 symbols after the last frame read, the block is judged; cut 8
        # after it, or where a late grid step pushes the frame past the end, it is not.
        rng = np.random.default_rng(101)
        for mode in ("150S", "300S", "600S", "1200S", "2400S"):
            bits, frames = script.block_layout(mode)
            blocks = {"150S": 4, "300S": 2}.get(mode, 1)
            sent = rng.bytes(blocks * bits // 8)
            read, end = blocks * frames - 2, 8 * len(sent)
            claims = (sent, flipped(sent, end - bits // 2), flipped(sent, end - 1))
            with self.subTest(mode, cut="after the filters' reach"):
                exact, *wrongs = self.on_air(mode, sent, read, claims, symbols=12)
                self.assertTrue(check.is_real(exact), exact)
                self.assertEqual([w["verdict"] for w in wrongs], ["content wrong"] * 2, wrongs)
            for cut, more in (("inside it", dict(symbols=8)),
                              ("late step", dict(symbols=41, late=(read - (read % 8 or 8), 42)))):
                with self.subTest(mode, cut=cut):
                    result, = self.on_air(mode, sent, read, (sent,), **more)
                    self.assertEqual((result["verdict"], result.get("why")),
                                     (check.CONTENT_UNVERIFIABLE, f"window check NOT VERIFIABLE in block {blocks}"), result)

    def test_the_tail_is_judged_once_the_audio_holds_the_frames_it_reads(self):
        # 600S, 45 bytes and EOM: 2 blocks, and the tail block reads up to frame 69.
        sent = np.random.default_rng(102).bytes(45)
        for symbols, tail in ((12, "checked"), (8, "not checked")):
            with self.subTest(symbols=symbols):
                result, = self.on_air("600S", sent, 70, (sent,), 1, symbols=symbols)
                self.assertEqual(result["tail"], tail, result)
                self.assertTrue(check.is_real(result), result)

    def test_whole_blocks_without_a_tail_need_their_last_bits(self):
        # 600L, one block: the wrong last bit leaves 2 far-off symbols of 5,720, and the block reads real.
        # With eom=1 and the EOM's block missing, "tail not checked" leaves the same bits open.
        sent = np.random.default_rng(98).bytes(360)
        for eom in (0, 1):
            with self.subTest(eom=eom):
                exact, wrong = self.on_air("600L", sent, 288, (sent, flipped(sent, 2879)), eom, silence=1)
                self.assertTrue(check.is_real(exact), exact)
                self.assertFalse(check.is_real(wrong), wrong)
                self.assertEqual((wrong["window_verdicts"], wrong["verdict"]), ({"1": "real"}, "content wrong"))

    def test_last_bits_in_every_mode(self):
        rng = np.random.default_rng(99)
        for mode, (per, cols) in SHAPE.items():
            u, k = STD_FRAME[mode[:-1]]
            repeat = STD_REPEAT[mode[:-1]]
            bits, frames = script.block_layout(mode)
            self.assertEqual((bits, frames), (check.block_bits(mode), 40 * cols // per // u))
            blocks = 4 if mode == "150S" else 2
            sent = rng.bytes(blocks * bits // 8)
            end = 8 * len(sent)
            base = real_keep(str(self.work), mode, sent, blocks)
            clean, tsym = base["r"], base["tsym"]
            # Endings: the last bit, bit 6 from the end, and an error over 14 bits that leaves 6 coded bits.
            wrongs = [flipped(sent, end - 1), flipped(sent, end - 6), flipped(sent, *self.light_path(end, 14))]

            def verdict(claim, level, seed=0):
                noise = np.random.default_rng(seed).normal(0, level / 2 ** .5, (*clean.shape, 2)) @ (1, 1j)
                keep = {"r": clean * np.exp(0.3j) + noise, "tsym": self.claimed(mode, sent, blocks, claim)}
                return script.last_bits_check(mode, claim, blocks, keep)[0]

            with self.subTest(mode):
                quiet = 0.05
                self.assertEqual(verdict(sent, quiet), "real")
                for claim in wrongs:
                    self.assertTrue(verdict(claim, quiet).startswith("NOT REAL"), verdict(claim, quiet))
                loud = 2.0 * repeat ** .5  # neither ending stands out: no verdict either way
                for seed in range(5):
                    for claim in (sent, *wrongs):
                        self.assertRegex(verdict(claim, loud, seed), r"^NOT VERIFIABLE: the last \d+ data bits: ")
                    # Far under the code's reach a wrong path always fits better; right bytes are still not refused.
                    self.assertRegex(verdict(sent, 4 * loud, seed), r"^NOT VERIFIABLE: ")
                # The last block cut 3 frames short, and a re-encoded block that is not the payload's.
                short = {"r": clean[:-3], "tsym": tsym[:-3]}
                self.assertIn("signal ends", script.last_bits_check(mode, sent, blocks, short)[0])
                other = {"r": clean, "tsym": self.claimed(mode, sent, blocks, wrongs[0])}
                self.assertIn("not the one expected", script.last_bits_check(mode, sent, blocks, other)[0])

    def test_symbols_that_are_not_finite_are_not_verifiable(self):
        sent = np.random.default_rng(103).bytes(45)
        base = real_keep(str(self.work), "600S", sent, 1)
        tsym, clean = base["tsym"], base["r"]
        self.assertEqual(script.last_bits_check("600S", sent, 1, {"r": clean, "tsym": tsym})[0], "real")
        for bad in (np.nan, np.inf, -np.inf, complex(0, np.nan), 1e200):
            for where in (slice(None), 5, 33, (12, 3), (12, 25)):  # all, one frame, one data and one probe symbol
                with self.subTest(bad=bad, where=where), np.errstate(all="ignore"):
                    r = clean.copy()
                    r[where] = bad
                    verdict = script.last_bits_check("600S", sent, 1, {"r": r, "tsym": tsym})[0]
                    if bad == 1e200 and where != slice(None):
                        self.assertNotIn("nan", verdict)  # finite: a crash, which may leave the rest to judge
                    else:
                        self.assertRegex(verdict, r"^NOT VERIFIABLE: the last 48 data bits: ")

    def test_last_bits_do_not_use_the_frames_with_other_probes(self):
        # A block's last two frames carry D1/D2 probes, not the scrambler's. Whatever they hold, in the last
        # block or in the one before it (whose last frame comes before frame 0), the odds are the same.
        rng = np.random.default_rng(100)
        in_first, in_tail = set(), set()
        for mode, (per, _) in SHAPE.items():
            u, k = STD_FRAME[mode[:-1]]
            repeat = STD_REPEAT[mode[:-1]]
            bits, frames = script.block_layout(mode)
            blocks = 4 if mode == "150S" else 2
            sent = rng.bytes(blocks * bits // 8)
            tsym = real_keep(str(self.work), mode, sent, blocks)["tsym"]
            r = script.PSK8[tsym] + rng.normal(0, 0.1, (*tsym.shape, 2)) @ (1, 1j)
            other = r.copy()
            for b in range(1, blocks + 1):
                other[b * frames - 2:b * frames] = 3 * rng.normal(0, 1, (2, u + k, 2)) @ (1, 1j)
            order = script.fetch_order(mode)
            for i in np.flatnonzero(order // 2 // repeat >= bits - 6):  # the symbols of the last 6 steps
                {0: in_first, frames - 2: in_tail, frames - 1: in_tail}.get(i // per // u, set()).add(mode)
            with self.subTest(mode):
                got = [script.last_bits_check(mode, sent, blocks, {"r": x, "tsym": tsym}) for x in (r, other)]
                self.assertEqual(got[0], got[1])
                self.assertEqual(got[0][0], "real")
        # The modes where those symbols do fall in frame 0, and in the two frames that are left out.
        self.assertEqual(in_first, {"150S", "150L", "300S", "300L", "600S", "600L", "1200S", "1200L", "2400S"})
        self.assertEqual(in_tail, {"150S", "150L", "2400S"})

    def claimed(self, mode, sent, blocks, claim):
        """The symbols the real transmitter gives for the claimed bytes (one transmission per claim)."""
        cache = self.__dict__.setdefault("_claimed", {})
        key = (mode, sent, claim)
        if key not in cache:
            cache[key] = real_keep(str(self.work), mode, sent, blocks, claim)["tsym"]
        return cache[key]

    @staticmethod
    def light_path(end, steps):
        """The data bits of the error path over the last `steps` bits, never merged, that changes the
        fewest coded bits in them."""
        best = {0x40: (sum(bin(0x40 & g).count("1") & 1 for g in (0x5B, 0x79)), (0,))}
        for t in range(1, steps):
            grown = {}
            for reg, (weight, path) in best.items():
                for b in (0, 1):
                    r = reg >> 1 | b << 6
                    w = weight + sum(bin(r & g).count("1") & 1 for g in (0x5B, 0x79))
                    if r >> 1 and w < grown.get(r, (99,))[0]:
                        grown[r] = (w, path + (t,) * b)
            best = grown
        weight, path = min(best.values())
        assert weight < 10, weight
        return [end - steps + t for t in path]



def recorded(mode, n, cut):
    """The report the real reencode_check.py printed for n bytes in mode (tests/recordings); a missing one fails."""
    header, body = recording.load(f"reencode_{mode}_{n}_{cut}.txt", "reencode_check.py", required=True)
    return body.decode()


def kind(line):
    """What a report line is: head, block, win (a block's window check), tail (a tail block), tailhead, end
    (the last bits check), or row (anything else, e.g. a window's own row)."""
    if not line.startswith("  "):
        return "head", 0
    for name, pattern in (("win", r"  block (\d+) window check"), ("block", r"  block (\d+): "),
                          ("tail", r"  tail block (\d+) "), ("end", r"  last bits check \(block (\d+)\)"),
                          ("tailhead", r"  tail (?:check|not checked)()")):
        m = re.match(pattern, line)
        if m:
            return name, int(m.group(1) or 0)
    return "row", 0


def pick(text, *kinds, blocks=None):
    """The lines of a recorded report of these kinds (block number in blocks, if given), in their order."""
    out = []
    for line in text.splitlines():
        k, i = kind(line)
        if k in kinds and (blocks is None or k in ("head", "tailhead") or i in blocks):
            out.append(line)
    return "\n".join(out)


def set_word(text, i, word, what="win"):
    """The verdict word of block i's window check (or of the last bits line) in a recorded report."""
    out = []
    for line in text.splitlines():
        k, n = kind(line)
        if k == what and n == i:
            line = re.sub(r"verdict .*$", f"verdict {word}", line)
        out.append(line)
    return "\n".join(out)


class ParserCheck(Bins):
    """content_check over the nested check's report text. The reports are recordings of the real
    reencode_check.py (tests/recordings, made by make_recordings.py) and are used as recorded, or with a
    verdict word replaced, a line removed or repeated, or a number changed: the corrupt input a parser must
    refuse. The class never skips: without the build or a recording it fails."""

    def verdict(self, report, payload, mode="600S", eom=None):
        (self.work / "reencode_check.py").write_text(
            f"import sys\nassert ('--require-rx-success' in sys.argv) == {bool(self.conf['require-pass-reports'])}\n"
            + "print(" + repr(report) + ")\n")
        start = float(re.search(r" start (\S+) s ", report).group(1)) if " start " in report else 0.1
        return check.content_check(self.conf, self.audio, {"start_s": start, "mode": mode, "eom": eom}, payload, 0, 1)

    def test_strict_needs_one_verdict_per_numbered_block(self):
        payload = b"x" * 45
        whole, tailed = recorded("600S", 45, "noeom"), recorded("600S", 45, "full")
        head, block, win, end = (pick(whole, k) for k in ("head", "block", "win", "end"))
        tail2, last = pick(tailed, "tail", blocks=(2,)), pick(tailed, "win", blocks=(2,))

        def run(*parts, text=None):
            return self.verdict(text if text is not None else "\n".join((head, *parts)), payload)

        self.assertTrue(check.is_real(self.verdict(whole, payload)))
        self.assertTrue(check.is_real(self.verdict(tailed, payload)))
        self.assertTrue(check.is_real(run(block, win, end)))
        self.assertTrue(check.is_real(run(block, win, tail2, last)))
        # One whole block and no tail: without its last bits line the end of the bytes was not judged.
        # With a tail block there is nothing left for the line to judge.
        for name, rows in (("no end line", (block, win)), ("end twice", (block, win, end, end)),
                           ("end of block 2", (block, win, end.replace("block 1", "block 2"))),
                           ("end cut", (block, win, end[:-5])),
                           ("end maybe", (block, win, re.sub(r"verdict .*", "verdict maybe", end))),
                           ("end NOT VERIFIABLE: x", (block, win, re.sub(r"verdict .*", "verdict NOT VERIFIABLE: x", end))),
                           ("end with no bits", (block, win, re.sub(r"verdict .*", "verdict NOT VERIFIABLE: the last 0 data bits: x", end))),
                           ("end and a tail", (block, win, end, tail2, last)),
                           ("block only", (block,)), ("window cut", (block, "  block 1 window check: cut")),
                           ("window of block 2", (block, last)), ("window twice", (block, win, win)),
                           ("block 100", (block.replace("block 1", "block 100"), win)),
                           ("agreement 8", (re.sub(r"agreement [0-9.]+", "agreement 8.000", block), win)),
                           ("tail without its window", (block, win, tail2)),
                           ("tail agreement 1.001", (block, win, re.sub(r"agreement [0-9.]+", "agreement 1.001", tail2), last))):
            with self.subTest(name):
                result = run(*rows)
                self.assertTrue(result["why"].startswith(check.CHECK_FAILED), result)
                self.assertFalse(check.is_real(result))
        # Only legacy callers may still use the pre-window agreement test, and it never judged the last bits.
        self.conf["require-pass-reports"] = False
        for name, rows, real in (("block", (block,), False), ("block, window", (block, win), False),
                                 ("block, end", (block, end), True), ("block, window, end", (block, win, end), True)):
            with self.subTest("legacy " + name):
                result = self.verdict("\n".join((head, *rows)), payload)
                self.assertEqual(check.is_real(result), real, result)

    def test_truncated_tail_cannot_verify_a_message(self):
        # 600S has 360 bits per block. The EOM and flush are 176 bits more.
        x26, x89 = recorded("600S", 26, "full"), recorded("600S", 89, "full")
        self.assertTrue(check.is_real(self.verdict(x26, b"x" * 26, eom=1)))
        self.assertTrue(check.is_real(self.verdict(x89, b"x" * 89, eom=1)))
        # Blocks are counted in bits: 990 bytes are 44 blocks of 300S (22.5 bytes), and the EOM a 45th.
        self.assertTrue(check.is_real(self.verdict(recorded("300S", 990, "full"), b"x" * 990, mode="300S", eom=1)))
        first, second = (pick(x26, "tail", "win", blocks=(i,)) for i in (1, 2))
        block1 = pick(x89, "block", "win", blocks=(1,))
        head26, head89 = pick(x26, "head"), pick(x89, "head")
        tailhead = pick(x26, "tailhead")
        self.assertRegex(tailhead, r"2 blocks")
        for name, n, text in (
                ("head only", 26, head26),
                ("one of two tail blocks", 26, "\n".join((head26, tailhead, first))),
                ("tail check says 1 block", 26, "\n".join((head26, tailhead.replace("2 blocks", "1 block"), first))),
                ("tail check says 3 blocks", 26, "\n".join((head26, tailhead.replace("2 blocks", "3 blocks"), first, second))),
                ("tail check twice", 26, "\n".join((head26, tailhead, tailhead, first, second))),
                ("block 1 and tail 2 without tail 3", 89, "\n".join((head89, block1, pick(x89, "tail", "win", blocks=(2,)))))):
            with self.subTest(name):
                result = self.verdict(text, b"x" * n, eom=1)
                self.assertTrue(result.get("why", "").startswith(check.CHECK_FAILED), result)
                self.assertFalse(check.is_real(result))

    def counted(self, mode, n, verdicts, sent=None, tail=False, eom=None, end="real"):
        """content_check over a recorded report of n bytes, with the window verdict of block i replaced by
        verdicts[i - 1] (whole blocks, then tail blocks) and the last bits verdict by `end`. The payload is
        `sent` bytes (or n): a strict prefix of it where sent > n."""
        text = recorded(mode, n, "full" if tail else "noeom")
        for i, word in enumerate(verdicts, 1):
            text = set_word(text, i, word)
        last = next((i for k, i in map(kind, text.splitlines()) if k == "end"), None)
        if last is not None:
            text = set_word(text, last, end, what="end")
        payload = b"x" * (sent or n)
        result = self.verdict(text, payload, mode=mode, eom=eom)
        whole = 8 * n // check.block_bits(mode)
        self.assertEqual(result.get("checked_bytes"), n if tail else whole * check.block_bits(mode) // 8, result)
        return result

    def test_count_stops_before_a_byte_coded_into_an_unjudged_block(self):
        # Data bit b changes coded bits at encoder steps b..b+6, so byte i needs
        # steps 8i..8i+13 inside the judged blocks. A block holds `bits` data bits.
        ok, unsure = "real", "NOT VERIFIABLE: stand-in"
        unverifiable = check.CONTENT_UNVERIFIABLE
        for name, mode, n, words, sent, verdict, verified in (
                # 600L, 2880 bits: block 1 ends on byte 359's last bit.
                ("600L", "600L", 1080, (ok, unsure, ok), None, unverifiable, 359),
                ("600L, two judged", "600L", 1080, (ok, ok, unsure), None, unverifiable, 719),
                # 600S, 360 bits: 45 bytes a block.
                ("short", "600S", 135, (ok, unsure, ok), None, unverifiable, 44),
                # 150S, 90 bits (11.25 bytes): two judged blocks are steps 0..179.
                # Byte 21 (bits 168..175) reaches step 181, so rounding to 22 bytes is not enough.
                ("150S, two judged", "150S", 45, (ok, ok, unsure, ok), None, unverifiable, 21),
                # 90 bits: byte 10 (bits 80..87) is coded into step 93.
                ("150S, one block", "150S", 45, (ok, unsure, ok, ok), None, unverifiable, 10),
                # 8 blocks are 720 bits, 90 bytes, and byte 89 is coded into step 725.
                ("150S, eight judged", "150S", 102, (ok,) * 8 + (unsure,), None, unverifiable, 89),
                # 300S, 180 bits (22.5 bytes): 360 bits end byte 44.
                ("300S", "300S", 68, (ok, ok, unsure), None, unverifiable, 44),
                ("first block", "600L", 720, (unsure, ok), None, unverifiable, 0),
                ("first block, 150S", "150S", 23, (unsure, ok), None, unverifiable, 0),
                # Whole blocks pass; the block after the last one was never compared.
                ("part", "600L", 800, (ok, ok), None, check.CONTENT_PART, 719),
                ("part, 150S", "150S", 26, (ok, ok), None, check.CONTENT_PART, 21),
                ("prefix", "600L", 720, (ok, ok), 1080, check.CONTENT_PREFIX, 719),
                ("prefix, part block", "600S", 100, (ok, ok), 135, check.CONTENT_PREFIX, 89),
                ("ok", "600L", 720, (ok, ok), None, "content ok", 720),
                ("ok, 600S", "600S", 45, (ok,), None, "content ok", 45),
                ("wrong", "600L", 1080, ("NOT REAL: stand-in", unsure, ok), None, "content wrong", 0),
                ("wrong part", "600L", 800, (ok, "NOT REAL: stand-in"), None, "content wrong", 0)):
            with self.subTest(name):
                result = self.counted(mode, n, words, sent=sent)
                self.assertEqual((result["verdict"], result["verified_bytes"]), (verdict, verified), result)
                self.assertEqual(check.is_real(result), verdict == "content ok", result)

    def test_the_last_bits_verdict_decides_the_last_bytes(self):
        ok, unsure = "real", "NOT VERIFIABLE: the last %d data bits: stand-in"
        for name, mode, n, words, end, verdict, verified in (
                ("last byte", "600L", 720, (ok, ok), unsure % 3, check.CONTENT_UNVERIFIABLE, 719),
                # An open error path may start before the last 6 bits: 17 bits reach into byte 717.
                ("three bytes", "600L", 720, (ok, ok), unsure % 17, check.CONTENT_UNVERIFIABLE, 717),
                ("one block, all open", "150S", 45, (ok,) * 4, unsure % 48, check.CONTENT_UNVERIFIABLE, 39),
                ("block before it", "600L", 720, (ok, unsure % 9), unsure % 48, check.CONTENT_UNVERIFIABLE, 359),
                ("wrong", "600L", 720, (ok, ok), "NOT REAL: stand-in", "content wrong", 0),
                ("wrong, block unsure", "600L", 720, (unsure % 9, ok), "NOT REAL: stand-in", "content wrong", 0)):
            for strict in (True, False):
                with self.subTest(name, strict=strict):
                    self.conf["require-pass-reports"] = strict
                    result = self.counted(mode, n, words, end=end)
                    self.assertEqual((result["verdict"], result["verified_bytes"]), (verdict, verified), result)
                    self.assertFalse(check.is_real(result))

    def test_count_uses_judged_tail_blocks(self):
        # 600S, 89 bytes: one block line, then tail blocks 2 and 3 (EOM and flush).
        for words, verified in ((("real", "NOT VERIFIABLE: x", "real"), 44),
                                # Byte 88's bits end at step 717, inside block 2.
                                (("real", "real", "NOT VERIFIABLE: x"), 89)):
            with self.subTest(words=words):
                result = self.counted("600S", 89, words, tail=True, eom=1)
                self.assertEqual(result["verified_bytes"], verified, result)

    def test_a_report_must_identify_the_decoded_bytes(self):
        text = recorded("600S", 3, "full")
        data = b"x" * 3
        sha = hashlib.sha256(data).hexdigest()[:12]
        self.assertIn(f"bytes=3 sha256 {sha}", text)
        self.assertIn("success=1", text)
        for name, report, payload in (
                ("empty", "", data), ("garbage", "garbage", data),
                ("success 0", text.replace("success=1", "success=0"), data),
                ("other bytes", text, b"xxy"),
                ("short sha", text.replace(sha, sha[:1]), data),
                ("long sha", text.replace(sha, sha + "Z"), data),
                ("other mode", text.replace(" 600S ", " 1200S ", 1), data)):
            with self.subTest(name):
                result = self.verdict(report, payload)
                self.assertTrue(result["why"].startswith(check.CHECK_FAILED), result)
                self.assertFalse(check.is_real(result))
        result = self.verdict(text, data)
        self.assertEqual(result["report_bytes"], len(data))
        self.assertEqual(result["report_sha256_prefix"], sha)
        # The whole report of the whole signal, with the EOM seen: the 3 bytes are verified by the tail block.
        self.assertTrue(check.is_real(self.verdict(text, data, eom=1)))
        # The same report cut off after its first line ("not checked (no whole block)"): nothing judged the bytes.
        first = text.splitlines()[0]
        self.assertIn("not checked (no whole block)", first)
        self.assertFalse(check.is_real(self.verdict(first, data)))
        cut = self.verdict(first, data, eom=1)
        self.assertFalse(check.is_real(cut))
        self.assertIn("missing EOM tail report", cut["why"])


if __name__ == "__main__":
    unittest.main()
