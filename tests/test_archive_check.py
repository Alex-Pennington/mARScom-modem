# SPDX-License-Identifier: GPL-3.0-or-later
"""Strict archive checking with local, deterministic receiver and checker stand-ins."""
import hashlib
import importlib.util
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
            "import sys\nassert '--require-rx-success' in sys.argv\nprint(" + repr(report) + ")\n")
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

        self.assertTrue(check.is_real(run(block, win)))
        self.assertTrue(check.is_real(run(block, win, tail, last)))
        for rows in ((block,), (block, "  block 1 window check: cut"), (block, last), (block, win, win),
                     (block.replace("block 1", "block 100"), win), (block.replace("1.000", "8.000"), win),
                     (block, win, tail), (block, win, tail.replace("1.000", "1.001"), last)):
            with self.subTest(rows=rows):
                result = run(*rows)
                self.assertTrue(result["why"].startswith(check.CHECK_FAILED), result)
                self.assertFalse(check.is_real(result))
        # Only legacy callers may still use the pre-window agreement test.
        self.conf["require-pass-reports"] = False
        (self.work / "reencode_check.py").write_text("print(" + repr(head + "\n" + block) + ")\n")
        result = check.content_check(self.conf, self.audio, {"start_s": 0.1, "mode": "600S"}, payload, 0, 1)
        self.assertTrue(check.is_real(result))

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
        self.assertTrue(check.is_real(check_report(45, True, *whole, no_room)))
        self.assertTrue(check.is_real(check_report(89, True, *whole, *second, tail(3), verdict(3))))
        # Whole blocks are counted in bytes, tails in bits. A sufficiently
        # long 300S payload can cover the EOM already (22 vs 22.5 bytes).
        covered = "  tail check (eom=1, 45 blocks): the block lines cover the data end (block 44)"
        rows = [line for i in range(1, 46) for line in (block.replace("block 1", f"block {i}"), verdict(i))]
        self.assertTrue(check.is_real(check_report(990, True, *rows, covered, mode="300S")))
        for n, has_whole, lines in (
                (26, False, ()),
                (45, True, whole),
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

    def counted(self, mode, n, verdicts, sent=None, tail=False, eom=None):
        """content_check over a stand-in report: the check decoded n bytes of an n-byte payload (or
        of the first n of `sent` bytes), with one block line per whole block and verdicts, one word
        per block and then per tail block."""
        payload = b"x" * (sent or n)
        digest = hashlib.sha256(payload[:n]).hexdigest()[:12]
        whole = n // check.block_bytes(mode)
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
        result = self.verdict("\n".join(x for x in lines if x), payload, mode=mode, eom=eom)
        self.assertEqual(result.get("checked_bytes"),
                         n if tail else whole * check.block_bytes(mode), result)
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
                # 150S, 90 bits, counted as 11 bytes: two judged blocks are steps 0..179.
                # Byte 21 (bits 168..175) reaches step 181, so rounding to 22 bytes is not enough.
                ("150S, two judged", "150S", 44, (ok, ok, unsure, ok), None, unverifiable, 21),
                # 90 bits: byte 10 (bits 80..87) is coded into step 93.
                ("150S, one block", "150S", 44, (ok, unsure, ok, ok), None, unverifiable, 10),
                # 8 blocks are 720 bits and 88 counted bytes end at bit 703.
                ("150S, no loss", "150S", 99, (ok,) * 8 + (unsure,), None, unverifiable, 88),
                # 300S, 180 bits, counted as 22 bytes: 360 bits end byte 44.
                ("300S", "300S", 66, (ok, ok, unsure), None, unverifiable, 44),
                ("first block", "600L", 720, (unsure, ok), None, unverifiable, 0),
                ("first block, 150S", "150S", 22, (unsure, ok), None, unverifiable, 0),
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
