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
import content_check as check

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

BUILD = Path(os.environ.get("CONF_BUILD") or ROOT / "build")
RX_BIN, TX_BIN = BUILD / "bM/bin/m110a_rx", BUILD / "bM/bin/modem_tx_wav"
HAVE_BUILD = os.access(RX_BIN, os.X_OK) and os.access(TX_BIN, os.X_OK)
NO_BUILD = "needs the real m110a_rx and modem_tx_wav (CONF_BUILD or build/bM/bin)"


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
        if not HAVE_BUILD:
            raise AssertionError(NO_BUILD)  # a failure, never a skip: CI builds both programs
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name)
        self.conf = {"bin-dir": tmp.name, "require-pass-reports": True}
        self.audio = np.zeros(8000, dtype="<i2")
        for src in (RX_BIN, TX_BIN):
            (self.work / src.name).symlink_to(src)


@unittest.skipUnless(HAVE_BUILD, NO_BUILD)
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



class ParserCheck(Bins):
    """content_check over the nested check's report text. The report lines are written here, not
    recorded. The class never skips: without the build it fails."""

    def verdict(self, report, payload=b"abc", mode="600S", eom=None):
        (self.work / "reencode_check.py").write_text(
            f"import sys\nassert ('--require-rx-success' in sys.argv) == {bool(self.conf['require-pass-reports'])}\n"
            + "print(" + repr(report) + ")\n")
        return check.content_check(self.conf, self.audio, {"start_s": 0.1, "mode": mode, "eom": eom}, payload, 0, 1)

    def test_strict_needs_one_verdict_per_numbered_block(self):
        payload = b"x" * 45
        sha = hashlib.sha256(payload).hexdigest()[:12]
        head = f"cut.wav: 600S start 0.1 s success=1 bytes=45 sha256 {sha}: data start 0.2 s"
        block = "  block 1: probe agreement 1.000, data agreement 1.000"
        tail = "  tail block 2 (data end, EOM, flush, zero padding): probe agreement 1.000, data agreement 1.000"
        win = "  block 1 window check: far off 0/450; verdict real"
        last = win.replace("block 1", "block 2")

        def run(*lines):
            return self.verdict("\n".join((head, *lines)), payload)

        end = end_line(1)
        self.assertTrue(check.is_real(run(block, win, end)))
        self.assertTrue(check.is_real(run(block, win, tail, last)))
        # One whole block and no tail: without its last bits line (an older check) the end of the
        # bytes was not judged. With a tail block there is nothing left for the line to judge.
        for rows in ((block, win), (block, win, end, end), (block, win, end_line(2)), (block, win, end[:-5]),
                     (block, win, end_line(1, "maybe")), (block, win, end_line(1, "NOT VERIFIABLE: x")),
                     (block, win, end_line(1, "NOT VERIFIABLE: the last 0 data bits: x")),
                     (block, win, end, tail, last), (block,), (block, "  block 1 window check: cut"), (block, last), (block, win, win),
                     (block.replace("block 1", "block 100"), win), (block.replace("1.000", "8.000"), win),
                     (block, win, tail), (block, win, tail.replace("1.000", "1.001"), last)):
            with self.subTest(rows=rows):
                result = run(*rows)
                self.assertTrue(result["why"].startswith(check.CHECK_FAILED), result)
                self.assertFalse(check.is_real(result))
        # Only legacy callers may still use the pre-window agreement test, and it never judged the last bits.
        self.conf["require-pass-reports"] = False
        for lines, real in (((block,), False), ((block, win), False), ((block, end), True), ((block, win, end), True)):
            (self.work / "reencode_check.py").write_text("print(" + repr("\n".join((head, *lines))) + ")\n")
            result = check.content_check(self.conf, self.audio, {"start_s": 0.1, "mode": "600S"}, payload, 0, 1)
            self.assertEqual(check.is_real(result), real, result)

    def test_truncated_tail_cannot_verify_a_message(self):
        def check_report(n, whole, *extra, mode="600S"):
            payload = b"x" * n
            digest = hashlib.sha256(payload).hexdigest()[:12]
            text = "data start 0.7 s" if whole else "not checked (no whole block)"
            head = f"cut.wav: {mode} start 0.1 s success=1 bytes={n} sha256 {digest}: {text}"
            return self.verdict("\n".join((head, *extra)), payload, mode=mode, eom=1)

        block = "  block 1: probe agreement 1.000, data agreement 1.000"
        def tail(i):
            return f"  tail block {i} (data end, EOM, flush, zero padding): probe agreement 1.000, data agreement 1.000"
        def verdict(i):
            return f"  block {i} window check: far off 0/450; verdict real"

        # 600S has 360 bits per block. Include the 176 EOM and flush bits.
        head = "  tail check (eom=1, 2 blocks): data start 0.7 s"
        first = (tail(1), verdict(1))
        second = (tail(2), verdict(2))
        whole = (block, verdict(1))
        self.assertTrue(check.is_real(check_report(26, False, head, *first, *second)))
        no_room = "  tail not checked (the signal ends before the last block does)"
        self.assertTrue(check.is_real(check_report(45, True, *whole, no_room, end_line(1))))
        self.assertTrue(check.is_real(check_report(89, True, *whole, *second, tail(3), verdict(3))))
        # Blocks are counted in bits: 990 bytes are 44 blocks of 300S (22.5 bytes), and the EOM a 45th.
        # An older check counted 22 bytes a block, 45 lines, and said that they cover the EOM.
        covered = "  tail check (eom=1, 45 blocks): the block lines cover the data end (block 44)"
        rows = [line for i in range(1, 46) for line in (block.replace("block 1", f"block {i}"), verdict(i))]
        self.assertTrue(check.is_real(check_report(990, True, *rows[:88], tail(45), verdict(45), mode="300S")))
        self.assertFalse(check.is_real(check_report(990, True, *rows, covered, mode="300S")))
        for n, has_whole, lines in (
                (26, False, ()),
                (45, True, whole),
                (45, True, (*whole, no_room)),
                (26, False, (head, *first)),
                (26, False, (head.replace("2 blocks", "1 block"), *first)),
                (26, False, (head.replace("2 blocks", "3 blocks"), *first, *second)),
                (26, False, (head, head, *first, *second)),
                (89, True, (*whole, *second)),
                (89, True, (*whole, covered.replace("45 blocks", "1 block")))):
            with self.subTest(n=n, lines=lines):
                result = check_report(n, has_whole, *lines)
                self.assertTrue(result.get("why", "").startswith(check.CHECK_FAILED), result)
                self.assertFalse(check.is_real(result))

    def counted(self, mode, n, verdicts, sent=None, tail=False, eom=None, end="real"):
        """content_check over a stand-in report: the check decoded n bytes of an n-byte payload (or
        of the first n of `sent` bytes), with one block line per whole block and verdicts, one word
        per block and then per tail block; end, the word on the last bits where the bytes need it."""
        payload = b"x" * (sent or n)
        digest = hashlib.sha256(payload[:n]).hexdigest()[:12]
        whole = 8 * n // check.block_bits(mode)
        text = "data start 0.7 s" if whole else "not checked (no whole block)"
        lines = [f"cut.wav: {mode} start 0.1 s success=1 bytes={n} sha256 {digest}: {text}"]
        for i, word in enumerate(verdicts, 1):
            if i == whole + 1 and tail:
                lines.append(f"  tail check (eom=1, {len(verdicts)} blocks): data start 0.7 s"
                             if not whole else "")
            agree = "probe agreement 1.000, data agreement 1.000"
            lines.append(f"  block {i}: {agree}" if i <= whole else
                         f"  tail block {i} (data end, EOM, flush, zero padding): {agree}")
            lines.append(f"  block {i} window check: far off 0/450; verdict {word}")
        if whole and not tail and 8 * n == whole * check.block_bits(mode):
            lines.append(end_line(whole, end))
        result = self.verdict("\n".join(x for x in lines if x), payload, mode=mode, eom=eom)
        self.assertEqual(result.get("checked_bytes"),
                         n if tail else whole * check.block_bits(mode) // 8, result)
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
        def head(data, success=1):
            sha = hashlib.sha256(data).hexdigest()[:12]
            return f"cut.wav: 600S start 0.1 s success={success} bytes={len(data)} sha256 {sha}: not checked (no whole block)"
        for text in ("", "garbage", head(b"abc", 0), head(b"abd"), head(b"abc").replace("ba7816bf8f01", "b"),
                     head(b"abc").replace("ba7816bf8f01", "ba7816bf8f01Z"), head(b"abc").replace("600S", "1200S")):
            with self.subTest(text=text):
                result = self.verdict(text)
                self.assertTrue(result["why"].startswith(check.CHECK_FAILED), result)
                self.assertFalse(check.is_real(result))
        for data in (b"ab", b"abc"):
            result = self.verdict(head(data))
            self.assertEqual(result["report_bytes"], len(data))
            self.assertEqual(result["report_sha256_prefix"], hashlib.sha256(data).hexdigest()[:12])
            self.assertFalse(check.is_real(result))


if __name__ == "__main__":
    unittest.main()
