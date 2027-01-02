# SPDX-License-Identifier: GPL-3.0-or-later
"""Strict archive checking with local, deterministic receiver and checker stand-ins."""
import argparse
import contextlib
import hashlib
import importlib.util
import io
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import numpy as np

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


# A 110A transmitter of its own, so the check is not tested against its own tables. Per mode: data
# and probe symbols a frame, coded bits a symbol, repeats, interleaver columns and column step.
MODES = {"150S": (20, 20, 1, 4, 18, 1), "150L": (20, 20, 1, 4, 144, 127), "300S": (20, 20, 1, 2, 18, 1),
         "300L": (20, 20, 1, 2, 144, 127), "600S": (20, 20, 1, 1, 18, 1), "600L": (20, 20, 1, 1, 144, 127),
         "1200S": (20, 20, 2, 1, 36, 19), "1200L": (20, 20, 2, 1, 288, 271),
         "2400S": (32, 16, 3, 1, 72, 55), "2400L": (32, 16, 3, 1, 576, 559)}


def points(mode, payload, eom=True):
    """The 8PSK index of each symbol after the preamble, a row per frame: the bytes, EOM, flush, zeros."""
    u, k, per, repeat, cols, step = MODES[mode]
    bits = [b >> i & 1 for b in payload for i in range(8)]
    if eom:
        bits += [0x4B65A5B2 >> i & 1 for i in range(31, -1, -1)] + [0] * 144
    coded, reg = [], 0
    for b in bits:
        reg = reg >> 1 | b << 6
        coded += [bin(reg & 0x5B).count("1") & 1, bin(reg & 0x79).count("1") & 1] * repeat
    size, sent = 40 * cols, []
    coded += [0] * (-len(coded) % size)
    for a in range(0, len(coded), size):
        matrix, row, col = {}, 0, 0
        for bit in coded[a:a + size]:
            matrix[row, col] = bit
            row = (row + 9) % 40
            col += row == 0
        for i in range(size):
            sent.append(matrix[i % 40, (i // 40 + i % 40 * step) % cols])
    gray = {1: (0, 4), 2: (0, 2, 6, 4), 3: (0, 1, 3, 2, 7, 6, 4, 5)}[per]
    data = np.array([gray[int("".join(map(str, sent[i:i + per])), 2)] for i in range(0, len(sent), per)])
    frames = np.hstack([data.reshape(-1, u), np.zeros((len(data) // u, k), int)])
    return (frames + script.SCR[np.arange(frames.size) % 160].reshape(frames.shape)) % 8


def flipped(payload, *bits):
    out = bytearray(payload)
    for b in bits:
        out[b // 8] ^= 1 << b % 8
    return bytes(out)


class ArchiveCheck(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name)
        self.conf = {"bin-dir": tmp.name, "require-pass-reports": True}
        self.audio = np.zeros(8000, dtype="<i2")
        for name in ("m110a_rx", "modem_tx_wav"):
            path = self.work / name
            path.write_text("#!/bin/sh\necho plausible\nexit 2\n")
            path.chmod(0o700)

    def test_child_exit_wins_over_stdout(self):
        args = (str(self.work / "m110a_rx"), self.audio, 8000, 0, self.work)
        self.assertEqual(script.decode(*args)[0], "plausible\n")
        with self.assertRaises(subprocess.CalledProcessError):
            script.decode(*args, dump=True, require_success=True)
        # The flag also reaches the actual CLI and through it the nested call.
        (self.work / "reencode_check.py").symlink_to(SCRIPT)
        code, failed, _ = check.run_content_check(self.conf, self.audio, 0, 1, 0)
        self.assertNotEqual(code, 0)
        self.assertTrue(failed)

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

    def on_air(self, mode, sent, frames, claims, eom=0, silence=0, symbols=0, late=None):
        """The real check over a clean signal of `sent` that holds `frames` frames, `symbols` symbols more and
        then `silence` s, its receiver and transmitter replaced: content_check's result for each payload of
        claims. late: (frame, symbols), the grid moves that many symbols later at that frame."""
        lead = 240 * (48 if mode.endswith("L") else 6)  # symbols of silence, as long as the preamble

        def audio(syms):
            x = np.zeros((lead + len(syms) + 7) * script.SPS, complex)
            x[lead * script.SPS:-7 * script.SPS:script.SPS] = script.PSK8[syms]
            return np.real(np.convolve(x, script.rrc(), "same") * np.exp(2j * np.pi * script.FC * np.arange(len(x)) / script.FS))

        syms = points(mode, sent)
        end = frames * syms.shape[1] + symbols
        if late:
            syms = np.insert(syms.ravel(), late[0] * syms.shape[1], np.zeros(late[1], int))
        heard = np.append(audio(syms.ravel())[:(lead + end) * script.SPS], np.zeros(silence * script.FS))
        saved = script.decode, script.tx_symbols
        self.addCleanup(lambda: (setattr(script, "decode", saved[0]), setattr(script, "tx_symbols", saved[1])))
        script.tx_symbols = lambda txp, m, payload, work: script.baseband(audio(points(m, payload).ravel()))
        results = []
        for claim in claims:
            script.decode = lambda *a, **k: (f"msg=1 mode={mode} start_s=0.0 success=1 eom={eom}\n  hex={claim.hex()}\n", heard)
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                script.check(argparse.Namespace(rx="", tx="", offset_hz=0.0, bytes=None, capture="cut.wav", frames_json=None,
                                                require_rx_success=False), None, script.FS, "")
            self.conf["require-pass-reports"] = True
            (self.work / "reencode_check.py").write_text("print(" + repr(out.getvalue()) + ")\n")
            results.append(check.content_check(self.conf, self.audio, {"start_s": 0.0, "mode": mode, "eom": eom}, claim, 0, 1))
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
        for mode, (u, k, per, repeat, cols, _) in MODES.items():
            bits, frames = script.block_layout(mode)
            self.assertEqual((bits, frames), (check.block_bits(mode), 40 * cols // per // u))
            blocks = 4 if mode == "150S" else 2
            sent = rng.bytes(blocks * bits // 8)
            end = 8 * len(sent)
            clean = script.PSK8[points(mode, sent)[:blocks * frames]]
            # Endings: the last bit, bit 6 from the end, and an error over 14 bits that leaves 6 coded bits.
            wrongs = [flipped(sent, end - 1), flipped(sent, end - 6), flipped(sent, *self.light_path(end, 14))]

            def verdict(claim, level, seed=0):
                noise = np.random.default_rng(seed).normal(0, level / 2 ** .5, (*clean.shape, 2)) @ (1, 1j)
                keep = {"r": clean * np.exp(0.3j) + noise, "tsym": points(mode, claim)[:blocks * frames]}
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
                short = {"r": clean[:-3], "tsym": points(mode, sent)[:blocks * frames - 3]}
                self.assertIn("signal ends", script.last_bits_check(mode, sent, blocks, short)[0])
                other = {"r": clean, "tsym": points(mode, wrongs[0])[:blocks * frames]}
                self.assertIn("not the one expected", script.last_bits_check(mode, sent, blocks, other)[0])

    def test_symbols_that_are_not_finite_are_not_verifiable(self):
        sent = np.random.default_rng(103).bytes(45)
        tsym = points("600S", sent)[:36]
        clean = script.PSK8[tsym]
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
        for mode, (u, k, per, repeat, *_) in MODES.items():
            bits, frames = script.block_layout(mode)
            blocks = 4 if mode == "150S" else 2
            sent = rng.bytes(blocks * bits // 8)
            tsym = points(mode, sent)[:blocks * frames]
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


# Issue #101: right bytes can read "content wrong" (non-strict, synthetic) when the audio ends in the
# padding after the EOM. Both cases are reproductions, off by default: REPRO_101=1 turns them on, so the
# default run stays green. They pass once #101 is fixed; until then the first is expected to fail.
REPRO_101 = os.environ.get("REPRO_101") == "1"
BUILD = Path(os.environ.get("CONF_BUILD") or ROOT / "build")
TOOLS_101 = {n: BUILD / "bM/bin" / n for n in ("m110a_rx", "modem_tx_wav")}


@unittest.skipUnless(REPRO_101, "issue #101 reproduction: set REPRO_101=1")
class Repro101(unittest.TestCase):
    @unittest.skipUnless(all(p.exists() for p in TOOLS_101.values()), "needs a build (CONF_BUILD or ./build)")
    def test_real_tx_cut_in_the_padding_after_the_eom_is_never_content_wrong(self):
        """The real transmitter, receiver and content check (non-strict). The payload is sent with its EOM; the
        audio is then cut at every 0.05 s through the last 1.2 s of the signal (two blocks at 600S), which
        takes in the block that holds the EOM and flush and the zero padding after them. The exact bytes must
        never read "content wrong": ok, part or not verifiable are all allowed."""
        from scipy.io import wavfile
        mode = "600S"  # one interleaver block is 45 bytes; 90 bytes puts the EOM and flush in the third block
        bad = []
        with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
            work = Path(tmp)
            for name, src in (("reencode_check.py", SCRIPT), *TOOLS_101.items()):
                (work / name).symlink_to(src)
            conf = {"bin-dir": tmp, "require-pass-reports": False}
            for size in (90, 68):  # 68: the data, EOM and flush end at a block boundary, so what follows is all padding
                payload = np.random.default_rng(101).bytes(size)
                (work / "in.bin").write_bytes(payload)
                subprocess.run([str(work / "modem_tx_wav"), "--mode", mode, "--lead", "0.5", "--tail", "0",
                                str(work / "in.bin"), str(work / "tx.wav")], check=True, capture_output=True)
                sr, x = wavfile.read(str(work / "tx.wav"))
                for back in np.arange(0.0, 1.21, 0.05):
                    end = len(x) / sr - back
                    rec = {"start_s": None, "mode": mode, "eom": 1}
                    result = check.content_check(conf, x, rec, payload, 0.0, end, sr=sr, work_dir=tmp)
                    if result["verdict"] == "content wrong":
                        bad.append((size, round(float(back), 2), result.get("why")))
        self.assertEqual(bad, [], "right bytes read content wrong at (payload bytes, seconds cut off the end, why)")

    @unittest.skipUnless(all(p.exists() for p in TOOLS_101.values()), "needs a build (CONF_BUILD or ./build)")
    def test_track_keeps_the_grid_when_the_audio_ends_in_the_padding(self):
        """HYPOTHESIS, not established: the last, short window in script.track() (a few probes, a search of
        +-50 symbols) locks a wrong offset. Real modem_tx_wav audio (90 bytes, 600S, three blocks of 36
        frames): track() over the whole signal gives the grid; over audio cut every 7 symbols through the last
        6 frames it must give the same offsets (within 2 samples) for every frame it returns."""
        from scipy.io import wavfile
        from scipy.signal import resample_poly
        u, k, nframes = 20, 20, 3 * 36
        with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
            work = Path(tmp)
            (work / "in.bin").write_bytes(np.random.default_rng(101).bytes(90))
            subprocess.run([str(TOOLS_101["modem_tx_wav"]), "--mode", "600S", "--lead", "0.5", "--tail", "0",
                            str(work / "in.bin"), str(work / "tx.wav")], check=True, capture_output=True)
            sr, x = wavfile.read(str(work / "tx.wav"))
        audio = resample_poly(x.astype(float), script.FS, sr)
        full = script.baseband(audio)
        d0 = script.find_data_start(full, int(1.0 * script.FS), int(1.2 * script.FS), u, k)[1]  # preamble 0.6 s after the 0.5 s lead
        ref = script.track(full, d0, u, k, nframes)
        bad = []
        for j in range(0, 6 * (u + k) // 7 + 1):
            bb = script.baseband(audio[:len(audio) - j * 7 * script.SPS])
            off = script.track(bb, d0, u, k, nframes)
            n = min(len(off), len(ref))
            if np.any(np.abs(off[:n] - ref[:n]) > 2):
                bad.append((j * 7, len(off), sorted(set((off[:n] - ref[:n]).tolist()))))
        self.assertEqual(bad, [], "track() offsets that differ from the whole signal's: (symbols cut, frames, differences)")


if __name__ == "__main__":
    unittest.main()
