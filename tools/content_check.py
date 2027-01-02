#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""The 110A content check: one verdict, in the same words, for every 110A burst from either radio.

m110a_rx's success=1 comes from probe quality, not from the bytes (110A has no CRC). This module
runs the modem's re-encode check (test/rx/reencode_check.py) over the copy m110a_rx decoded and
says whether the bytes are the ones sent. Two callers use it, and nothing else decides a 110A
verdict:

  tools/gale_rx.py        the FT-897D's recordings (gale-rx's decoder)
  tools/modem_verdict.py  the RSP2's captures (ale-engine's capture hook)
  tools/live_110a.py      each burst the live decoder delivers, over the burst's own audio, as it
                          ends (gale-rx writes its verdict to the RX event log)

  run_content_check(conf, x, a0, end, offset_hz)  the check over x[a0, end) s, parsed
  serial_content_check(conf, x, waveform, rec, payload)  the verdict on one 110D or Appendix C
                                                  burst (test/rx/reencode_serial.py), for burst_result
  content_check(conf, x, rec, payload, a0, end)   the content verdict on one message
  is_real(content)                                True only when every byte is verified
  burst_result(success, content)                  (result, why) in the station's words

conf names the directory that holds reencode_check.py, modem_tx_wav and m110a_rx ("bin-dir").

burst_result's words are the ones the RX event log (tools/rx_events.py, docs/rx-events.md) and
every view of a burst use:

  real           the check verified every byte
  content wrong  a checked block fails: the bytes are not the ones sent; stored and marked,
                 never sent on
  UNVERIFIED     decoded, and not every byte verified (no check, or it vouched for only part)
  no decode      found, and not decoded
  not checked    nothing to judge (an event that is not about one decoded burst)
"""
import hashlib
import os
import re
import subprocess
import sys

# The words of a burst's result (burst_result), and of the RX event log's "result" field.
REAL = "real"
UNVERIFIED = "UNVERIFIED"
CONTENT_WRONG = "content wrong"
NO_DECODE = "no decode"
NOT_CHECKED = "not checked"
RESULTS = (REAL, UNVERIFIED, CONTENT_WRONG, NO_DECODE, NOT_CHECKED)


def errno_name(e):
    import errno as _errno
    return _errno.errorcode.get(getattr(e, "errno", None) or 0, type(e).__name__)


def bin_path(conf, name):
    return os.path.join(conf["bin-dir"], name)


# The modem's old yardstick: right bytes give data agreement within this of the probes'. It judges
# only a check that prints no window verdicts; where the check prints them, they decide.
CONTENT_FIT = 0.03
BLOCK_RE = re.compile(r"block (\d+): probe agreement ([0-9.]+), data agreement ([0-9.]+)")
HEAD_RE = re.compile(r": (\S+) start (\S+) s success=(\d) bytes=(\d+)(?: sha256 ([0-9a-f]+))?")
# A message the check reports this close to gale-rx's start is the same message (gale-rx keeps one
# message per second, so two are never this close).
CONTENT_MATCH_S = 0.5
# The window check, when the check prints it (modem fix/reencode-check-fade): per block and per tail
# block, "  block N window check: ...; verdict real" or "...; verdict NOT REAL: <why>". Tail blocks
# (eom=1: the data's last partial block, the EOM, the coder flush and zero padding) are numbered on
# from the whole blocks; under one whole block their own "  tail check" line comes first.
# Any verdict text is read here; one that is not "real", "NOT REAL: ..." or "NOT VERIFIABLE: ..."
# fails the message (check failed), never passes it.
WINDOW_VERDICT_RE = re.compile(r"  block (\d+) window check: .*; verdict (.*)$")
WINDOW_VERDICT_OK = re.compile(r"real$|NOT REAL: .+$|NOT VERIFIABLE: .+$")
TAIL_BLOCK_RE = re.compile(r"  tail block (\d+) \([^)]*\): probe agreement ([0-9.]+), data agreement ([0-9.]+)")
TAIL_CHECK = "  tail check ("
TAIL_COUNT = re.compile(r"  tail check \(eom=1, (\d+) blocks?\): data start ")
TAIL_NOT_CHECKED = "  tail not checked ("
# When the bytes fill whole blocks and no tail block follows, the last data bits have only part of
# their coded bits in a compared block, and one "last bits check" line gives the verdict on them. A
# message that needs the line and lacks it, or whose line leaves 0 bits open, fails (check failed), strict
# or not.
LAST_BITS = "  last bits check ("
LAST_BITS_RE = re.compile(r"  last bits check \(block (\d+)\): .*; verdict "
                          r"(real|NOT REAL: .+|NOT VERIFIABLE: the last ([1-9]\d*) data bits: .+)$")
CONTENT_PREFIX = "content ok on a prefix"
# Every whole block fits, but a last block that is not whole was never compared: only checked_bytes
# of the payload are verified, so the message is not real.
CONTENT_PART = "content ok on the whole blocks only"
# Every block fits and none shows wrong bytes, but in some block the check could not have seen a
# small error (its window check says NOT VERIFIABLE): not real, and not wrong either.
CONTENT_UNVERIFIABLE = "content not verifiable"
OTHER_BYTES = "the check decoded other bytes than gale-rx did"
CHECK_FAILED = "check failed"
CONTENT_TIMEOUT_S = 3600


def block_bytes(mode):
    """Whole bytes per interleaver block of a standard 110A mode (a block lasts as long as the preamble:
    4.8 s long, 0.6 s short); None for any other mode. 150S and 300S blocks hold 11.25 and 22.5
    bytes, so blocks are counted with block_bits(), as the check counts them."""
    rate, il = mode[:-1], mode[-1:]
    if rate not in ("150", "300", "600", "1200", "2400") or il not in ("L", "S"):
        return None
    return int(int(rate) * (4.8 if il == "L" else 0.6) / 8)


def block_bits(mode):
    """Data bits per interleaver block of a standard 110A mode (block_bytes(mode) is not None)."""
    return int(mode[:-1]) * (48 if mode.endswith("L") else 6) // 10


def eom_blocks(mode, size):
    """Match reencode_check.tail in bits, including the EOM and coder flush."""
    if block_bytes(mode) is None:
        return None
    bits = block_bits(mode)
    return (size * 8 + 32 + 144 + bits - 1) // bits


# Data bits before a judged block's end that an error path still open there may start in: the last bits
# check's LAST_BITS (reencode_check.py), a margin over the code's reach (such a path changes under 10 coded
# bits in the block). It is not a proof that the window check would see everything outside it: the window
# check also leaves out the coded bits that fall in a block's last TAIL frames, which
# visible_code_weight() (reencode_check.py, #99) accounts for in the power estimate, not this margin.
EDGE_BITS = 48


def covered_bytes(mode, blocks):
    """Bytes, from the first, that the first `blocks` interleaver blocks vouch for, where the block
    after them was not judged. The K=7 code carries data bit b into the coded bits of steps b to b + 6,
    so byte i, bits 8i to 8i + 7, reaches step 8i + 13: its coded bits must all lie in those blocks. More
    than that: an error that starts before the last judged block's end and is still open there shows
    fewer than 10 coded bits in it, too few for the window check to be sure of, and such a path may start
    EDGE_BITS bits back (#100: a wrong byte 16 bits from the edge was counted). A byte counts only when
    its last bit lies more than EDGE_BITS bits before the end of the judged blocks."""
    return max(0, (blocks * block_bits(mode) - EDGE_BITS) // 8)


def _lower_priority(n):
    """A preexec_fn that lowers the child's priority by n (os.nice), or None for n 0."""
    if not n:
        return None

    def lower():
        try:
            os.nice(n)
        except OSError:
            pass
    return lower


def run_content_check(conf, x, a0, end, offset_hz, sr=8000, nice=0, work_dir=None):
    """The modem's re-encode check (test/rx/reencode_check.py) over x[a0, end) s, the very copy
    gale-rx's m110a_rx decoded, at its offset. m110a_rx ends a message without EOM where the signal
    drops, against a level it sets from the audio before the preamble, so a copy that starts
    elsewhere can end the message elsewhere and decode fewer blocks. On the same samples the check's
    m110a_rx decodes what gale-rx's did. None when the tool is missing, else (exit, failed, messages):
    failed is why the run as a whole failed (it crashed, timed out or could not start) or None; each
    message {start_s in the recording's seconds, mode, bytes, sha (12 hex or None), skipped (the
    check said "not checked"), blocks [(probe, data)], garbled (its lines do not add up)}. A crash
    leaves the messages printed before it whole: the check prints a message only once it is done.
    nice: how much lower than the caller the check runs (the live decoder's, so the stream it feeds
    the modem never waits on a check). work_dir: where its files go (default: tempfile's directory)."""
    rc, tx, rx = (bin_path(conf, n) for n in ("reencode_check.py", "modem_tx_wav", "m110a_rx"))
    if not (os.path.isfile(rc) and os.access(tx, os.X_OK) and os.access(rx, os.X_OK)):
        return None
    from scipy.io import wavfile
    import tempfile
    work = tempfile.mkdtemp(prefix="gale-rx-rc-", dir=work_dir)  # in the work dir (decode() points tempfile there)
    strict = conf.get("require-pass-reports")
    code, failed, stdout = None, None, ""
    try:
        cut = os.path.join(work, "cut.wav")
        wavfile.write(cut, sr, x[int(a0 * sr):int(end * sr)])  # decode_cut's own slice
        options = ["--require-rx-success"] if strict else []
        p = subprocess.run([sys.executable, "-I", rc, cut, "--rx", rx, "--tx", tx,
                            "--offset-hz", str(offset_hz), "--work", work, *options],
                           capture_output=True, text=True, timeout=CONTENT_TIMEOUT_S, preexec_fn=_lower_priority(nice))
        code, stdout = p.returncode, p.stdout
        if code != 0:
            failed = f"the check exited {code}"
    except subprocess.TimeoutExpired as e:
        failed = f"the check ran past {CONTENT_TIMEOUT_S} s"
        stdout = e.stdout.decode("utf-8", "replace") if isinstance(e.stdout, bytes) else (e.stdout or "")
    except OSError as e:
        failed = f"the check did not run ({errno_name(e)})"
    finally:
        for f in os.listdir(work):  # files made for this check, removed by exact path
            os.unlink(os.path.join(work, f))
        os.rmdir(work)
    msgs = []
    for ln in stdout.splitlines():
        # The window check (modem fix/reencode-check-fade): new lines after the block lines, never
        # matched by BLOCK_RE or HEAD_RE. Each belongs to the message above it.
        w = WINDOW_VERDICT_RE.match(ln) or TAIL_BLOCK_RE.match(ln)
        if w or ln.startswith((TAIL_CHECK, TAIL_NOT_CHECKED, LAST_BITS)):
            if msgs:
                m = msgs[-1]
                if ln.startswith(LAST_BITS):
                    last = LAST_BITS_RE.match(ln)
                    if not last or "last_bits" in m or int(last.group(1)) != len(m["blocks"]):
                        m["garbled"] = True
                    else:
                        m["last_bits"] = (last.group(2), int(last.group(3) or 0))
                    continue
                if strict and ln.startswith(TAIL_CHECK):
                    count = TAIL_COUNT.match(ln)
                    if not count or "tail_count" in m or m["tail"]:
                        m["garbled"] = True
                    else:
                        m["tail_count"] = int(count.group(1))
                if ln.startswith(TAIL_NOT_CHECKED):
                    m["tail"] = "not checked"
                elif ln.startswith(TAIL_CHECK):
                    m["tail_head"] = True
                elif w.re is WINDOW_VERDICT_RE:
                    if int(w.group(1)) in m["window"] or not WINDOW_VERDICT_OK.match(w.group(2)):
                        m["garbled"] = True  # a verdict twice, or one gale-rx does not know
                    m["window"][int(w.group(1))] = w.group(2)
                else:
                    try:
                        m["tail_blocks"].append((int(w.group(1)), float(w.group(2)), float(w.group(3))))
                    except ValueError:
                        m["garbled"] = True
            continue
        b = BLOCK_RE.search(ln)
        if b:
            if msgs:
                try:
                    if strict and (b.start() != 2 or int(b.group(1)) != len(msgs[-1]["blocks"]) + 1):
                        msgs[-1]["garbled"] = True
                    msgs[-1]["blocks"].append((float(b.group(2)), float(b.group(3))))
                except ValueError:
                    msgs[-1]["garbled"] = True
            continue
        if strict and msgs and ln.startswith(("  block ", "  tail block ")):
            msgs[-1]["garbled"] = True  # truncated block or window verdict
            continue
        h = HEAD_RE.search(ln)
        if h:
            try:
                start = float(h.group(2)) + a0
            except ValueError:
                if msgs:
                    msgs[-1]["garbled"] = True  # a head that does not parse: the message before is in doubt too
                continue
            msgs.append({"start_s": start, "mode": h.group(1), "bytes": int(h.group(4)), "sha": h.group(5),
                         "skipped": ": not checked (" in ln, "blocks": [], "garbled": False,
                         "window": {}, "tail_blocks": [], "tail": None})
            if strict:
                msgs[-1]["success"] = h.group(3) == "1" and ln[h.end():].startswith(
                    (": data start ", ": not checked ("))
    for m in msgs:  # the check prints one row per whole block of its bytes, or none when it skips
        bits = block_bits(m["mode"]) if block_bytes(m["mode"]) else None
        want = 0 if m["skipped"] else (8 * m["bytes"] // bits if bits else None)
        if want is None or len(m["blocks"]) != want:
            m["garbled"] = True
            continue
        # Tail blocks follow the whole blocks in number, and under no whole block come only after
        # their own "tail check" line. A check that prints window verdicts prints one per block.
        nums = [n for n, _, _ in m["tail_blocks"]]
        if nums:
            if (nums != list(range(want + 1, want + 1 + len(nums))) or m["tail"]
                    or (want == 0) != bool(m.get("tail_head"))):
                m["garbled"] = True
                continue
            m["tail"] = "checked"
        elif m.get("tail_head"):
            m["garbled"] = True  # a tail check with no tail block
            continue
        if ("last_bits" in m) != bool(want and not nums and 8 * m["bytes"] == want * bits):
            m["garbled"] = True  # the end of the bytes was not judged (an older check), or judged twice
            continue
        # The strict checker emits a verdict for every whole and tail
        # block. No verdicts at all must not select the older flat test.
        if strict:
            if m["skipped"] and bits and 8 * m["bytes"] >= bits:
                m["garbled"] = True
            # A truncated report can lose the last tail block AND its
            # verdict. Contiguous row numbers alone cannot expose that.
            if m["tail"] or "tail_count" in m:
                total = eom_blocks(m["mode"], m["bytes"])
                if (total is None or m.get("tail_count", total) != total
                        or (nums and want + len(nums) != total)):
                    m["garbled"] = True
            rows = m["blocks"] + [(pa, da) for _, pa, da in m["tail_blocks"]]
            if any(not (0 <= pa <= 1 and 0 <= da <= 1) for pa, da in rows):
                m["garbled"] = True
        if (strict or m["window"]) and sorted(m["window"]) != list(range(1, want + 1 + len(nums))):
            m["garbled"] = True
    return code, failed, msgs


def content_check(conf, x, rec, payload, a0, end, cache=None, sr=8000, nice=0, work_dir=None):
    """The content verdict on one gale-rx message: its payload bytes, decoded from the copy
    [a0, end) s. The check runs once per copy and offset (cache). rec["start_s"] picks the
    check's message by its start; a live burst (tools/live_110a.py) has no start of the check's
    decoder to give, so with start_s None the check's message is the one whose bytes are these
    (or a prefix of them), in rec's mode, else the first it decoded (whose other bytes then say
    so). Verdicts:
      "content ok": the check decoded the same bytes, every byte lies in a whole block or a tail block,
        every block passes (its window verdict is real; from a check with no window lines, its data
        agreement is within CONTENT_FIT of the probe agreement, or above), and so does the last bits
        check where no tail block follows the bytes;
      CONTENT_PART: the same, except that a last block is not whole and was never compared;
      CONTENT_PREFIX: the check decoded a strict prefix of gale-rx's bytes and every checked block
        passes (the rest is not verified);
      "content wrong": a checked block fails, on the whole payload or on a prefix;
      "not checked": the tool is missing, the check failed (crashed, timed out, or printed lines
        that do not add up for this message), it found no message at gale-rx's start, it checked no
        block, or it decoded other bytes (different at some position, or longer, or another mode).
    The check compares whole interleaver blocks only, so the coverage is kept beside every verdict
    it reached: checked_bytes (the bytes that end inside the whole blocks) of payload_bytes,
    checked_blocks of payload_blocks, and partial_last_block_bytes, the bytes that end in a last block
    that is not whole and is never compared, unless the check prints its tail blocks (eom=1: the last
    partial block, the EOM, the flush and padding), and then checked_bytes is all of its bytes. A check that prints
    window verdicts is judged on them alone, never on CONTENT_FIT: a message is "content wrong"
    when any block or tail block's verdict is NOT REAL ("why" names the blocks); with no NOT REAL, a NOT VERIFIABLE block makes it
    CONTENT_UNVERIFIABLE; the verdict on the last data bits (the "last bits check" line, where whole blocks
    end the bytes and no tail block follows) counts the same way; a verdict word gale-rx does not
    know fails the message; "tail not
    checked" leaves the tail unchecked. verified_bytes is how many bytes from the first the check
    vouches for: all on "content ok" and 0 on "content wrong". On the other three verdicts a byte
    counts only if every block that carries its coded bits was judged and it ends EDGE_BITS before the last judged block's end (covered_bytes): the blocks
    before the first NOT VERIFIABLE one on CONTENT_UNVERIFIABLE (or all but the last bytes, where only
    the last data bits are NOT VERIFIABLE), the blocks compared on CONTENT_PART and CONTENT_PREFIX, and
    never more than checked_bytes. Only lengths and hashes
    are kept."""
    key = (a0, end, rec.get("offset_hz", 0.0))
    if cache is None or key not in cache:
        r = run_content_check(conf, x, a0, end, rec.get("offset_hz", 0.0), sr, nice, work_dir)
        if cache is not None:
            cache[key] = r
    else:
        r = cache[key]
    if r is None:
        return {"verdict": "not checked", "why": "re-encode check not installed"}
    code, failed, msgs = r
    out = {"exit": code, "cut_s": [round(a0, 3), round(end, 3)], "blocks": []}
    strict = conf.get("require-pass-reports")
    if strict and (code != 0 or failed):
        out.update(verdict="not checked", why=f"{CHECK_FAILED}: {failed or 'unsuccessful receiver'}")
        return out
    if rec.get("start_s") is None:
        def ours(m):
            n = m["bytes"]
            return (m["mode"] == rec.get("mode") and bool(m["sha"]) and 0 < n <= len(payload)
                    and hashlib.sha256(payload[:n]).hexdigest().startswith(m["sha"]))
        near = sorted((m for m in msgs if ours(m)), key=lambda m: -m["bytes"]) or msgs[:1]
        missing = "the check found no message in the burst's audio"
    else:
        near = [m for m in msgs if abs(m["start_s"] - rec["start_s"]) <= CONTENT_MATCH_S]
        missing = "the check found no message at gale-rx's start"
    if not near:
        # A run that failed may have stopped before this message: that is no evidence of no message.
        out.update(verdict="not checked", why=f"{CHECK_FAILED}: {failed or missing}" if failed or strict else missing)
        return out
    m = near[0] if rec.get("start_s") is None else min(near, key=lambda m: abs(m["start_s"] - rec["start_s"]))
    if m["garbled"]:
        out.update(verdict="not checked", why=f"{CHECK_FAILED}: its output for this message does not add up"
                   + (f" ({failed})" if failed else ""))
        return out
    out["blocks"] = [{"probe_agreement": pa, "data_agreement": da} for pa, da in m["blocks"]]
    n = m["bytes"]
    mode_ok = m["mode"] == rec.get("mode")
    same = (mode_ok and bool(m["sha"]) and n == len(payload)
            and hashlib.sha256(payload).hexdigest().startswith(m["sha"]))
    prefix = (mode_ok and bool(m["sha"]) and 0 < n < len(payload)
              and hashlib.sha256(payload[:n]).hexdigest().startswith(m["sha"]))
    if strict:
        # The checker prints the first 12 hex characters. Require all of
        # them for the exact bytes it claims, including a shorter prefix.
        if not (m.get("success") and (same or prefix) and len(m["sha"]) == 12):
            out.update(verdict="not checked", why=f"{CHECK_FAILED}: no matching successful receiver report")
            return out
        # With EOM, the re-encoder always describes the tail, even if
        # it had no room to check it. Do not mistake a missing section
        # for an ordinary no-EOM report or a genuine shorter prefix.
        if same and rec.get("eom") == 1 and block_bytes(m["mode"]) and not m["tail"]:
            out.update(verdict="not checked", why=f"{CHECK_FAILED}: missing EOM tail report")
            return out
        out.update(report_bytes=n, report_sha256_prefix=m["sha"])
    if not (same or prefix):
        out.update(verdict="not checked", why=OTHER_BYTES, check_bytes=n)
        return out
    tail = m.get("tail_blocks", [])
    if m.get("tail"):
        out["tail"] = m["tail"]
    if tail:
        out["tail_blocks"] = [{"block": b, "probe_agreement": pa, "data_agreement": da} for b, pa, da in tail]
    if m.get("window"):
        out["window_verdicts"] = {str(k): v for k, v in sorted(m["window"].items())}
    if not m["blocks"] and not tail:
        out.update(verdict="not checked", why="no block checked (a mode without probes, or no whole block)"
                   + ("; the tail was not checked" if m.get("tail") == "not checked" else ""))
        return out
    rows = m["blocks"] + [(pa, da) for _, pa, da in tail]
    gap = min(da - pa for pa, da in rows)
    out["data_minus_probe"] = round(gap, 3)
    bits = block_bits(m["mode"])  # known: a message with rows and an unknown mode is garbled
    # The tail blocks (eom=1) cover the bytes after the whole blocks, through the EOM.
    checked = n if tail else len(m["blocks"]) * bits // 8
    out.update(checked_bytes=checked, payload_bytes=len(payload), checked_blocks=len(m["blocks"]),
               payload_blocks=-(-8 * len(payload) // bits))
    if 8 * len(payload) % bits:
        out["partial_last_block_bytes"] = len(payload) - 8 * len(payload) // bits * bits // 8
    win = m.get("window", {})
    not_real = sorted(k for k, v in win.items() if v.startswith("NOT REAL"))
    unverifiable = sorted(k for k, v in win.items() if v.startswith("NOT VERIFIABLE"))
    last, open_bits = m.get("last_bits", ("real", 0))
    if "last_bits" in m:
        out["last_bits_verdict"] = last
    # A check that prints window verdicts prints one for every block and tail block (the parse
    # fails the message otherwise), and that verdict decides: it scales the fit to each block's
    # SNR, where the flat CONTENT_FIT calls right bytes wrong. CONTENT_FIT decides only on output
    # from an older check, with no window lines.
    flat_wrong = not win and gap < -CONTENT_FIT
    if flat_wrong or not_real or last.startswith("NOT REAL"):
        out["verdict"] = "content wrong"
        if not_real:
            out["why"] = f"window check NOT REAL in block {', '.join(map(str, not_real))}"
        elif not flat_wrong:
            out["why"] = "last bits check NOT REAL"
    elif unverifiable:
        # No block shows wrong bytes, but at some block's SNR a small error would not have shown:
        # the bytes may well be right, and they are not verified. The bytes coded wholly into
        # the blocks before the first such block are.
        out["verdict"] = CONTENT_UNVERIFIABLE
        out["why"] = f"window check NOT VERIFIABLE in block {', '.join(map(str, unverifiable))}"
    elif not same:
        out["verdict"] = CONTENT_PREFIX
    elif open_bits:
        # Every block passes; only the end of the bytes, which the signal holds in part, is open.
        out["verdict"] = CONTENT_UNVERIFIABLE
        out["why"] = f"last bits check NOT VERIFIABLE in the last {open_bits} data bits"
    elif checked < len(payload):
        out["verdict"] = CONTENT_PART
    else:
        out["verdict"] = "content ok"
    # The bytes the check vouches for, from the first: all of them on "content ok", none when a
    # block fails; else those coded wholly into the judged blocks, up to the first that was not.
    if out["verdict"] == "content ok":
        verified = len(payload)
    elif out["verdict"] == "content wrong":
        verified = 0
    elif unverifiable:
        verified = min(checked, covered_bytes(m["mode"], min(unverifiable) - 1))
    else:
        # open_bits is at most EDGE_BITS (the last bits check's LAST_BITS) and the last bits line appears only where
        # 8 * n fills the blocks exactly, so covered_bytes() is never larger than the (8 * n - open_bits) // 8
        # term: that term cannot be the smaller one now. Kept for the day the margins differ.
        verified = min(checked, covered_bytes(m["mode"], len(m["blocks"]) + len(tail)), (8 * n - open_bits) // 8)
    out["verified_bytes"] = verified
    return out


# 110D and Appendix C: reencode_serial.py's verdict in the words content_check uses.
SERIAL_TX = {"110D": ("110d", "m110d_tx"), "110B-AppC": ("appc", "appc_tx")}
SERIAL_VERDICTS = {"real": "content ok", "NOT REAL": "content wrong", "NOT VERIFIABLE": CONTENT_UNVERIFIABLE}
SERIAL_PAD_S = 3.0  # audio kept either side of the burst the receiver reported


def serial_content_check(conf, x, waveform, rec, payload, sr=8000, nice=0, work_dir=None):
    """The content verdict on one decoded 110D or Appendix C burst of the audio x (int16 at sr):
    payload, the bytes its receiver delivered, against the signal. rec: mode ("WID6 short",
    "3200S"), start_s, end_s, offset_hz (the carrier above 1800 Hz), eom, and Appendix C's variant.
    conf names the directory ("bin-dir") holding reencode_serial.py and the waveform's transmitter.
    Verdicts as content_check's: "content ok" (every byte), "content wrong", "content not
    verifiable", "not checked" (a tool is missing or failed). A verdict carries the 110A record's
    names: exit, report_bytes and report_sha256_prefix (the script's), payload_bytes,
    verified_bytes, and blocks, numbered from 1 with one verdict each."""
    name, program = SERIAL_TX[waveform]
    script, tx = bin_path(conf, "reencode_serial.py"), bin_path(conf, program)
    if not (os.path.isfile(script) and os.access(tx, os.X_OK)):
        return {"verdict": "not checked", "why": "re-encode check not installed"}
    mode, start, end = rec.get("mode"), rec.get("start_s"), rec.get("end_s")
    if not payload or not isinstance(mode, str) or not isinstance(start, (int, float)):
        return {"verdict": "not checked", "why": "no bytes, mode or start to check"}
    import json
    import tempfile
    from scipy.io import wavfile
    a0 = max(0.0, start - SERIAL_PAD_S)
    end = end + SERIAL_PAD_S if isinstance(end, (int, float)) and end > start else len(x) / sr
    try:
        with tempfile.TemporaryDirectory(prefix="content-", dir=work_dir) as work:
            cut, data = os.path.join(work, "cut.wav"), os.path.join(work, "payload.bin")
            wavfile.write(cut, sr, x[int(a0 * sr):int(end * sr)])
            with open(data, "wb") as f:
                f.write(payload)
            options = ["--no-eom"] if rec.get("eom") in (0, False) else []
            if waveform == "110B-AppC":
                options += ["--variant", str(int(rec.get("variant") or 0))]
            p = subprocess.run([sys.executable, "-I", script, cut, "--waveform", name, "--mode", mode,
                                "--bytes", data, "--tx", tx, "--start", str(start - a0),
                                "--offset-hz", str(rec.get("offset_hz") or 0.0), "--work", work, *options],
                               capture_output=True, text=True, timeout=CONTENT_TIMEOUT_S,
                               preexec_fn=_lower_priority(nice))
        if p.returncode:
            return {"verdict": "not checked", "why": f"{CHECK_FAILED}: the check exited {p.returncode}"}
        out = json.loads(p.stdout)
        verdict, why, blocks = SERIAL_VERDICTS[out["verdict"]], str(out["why"]), list(out["blocks"])
        report = {k: out[k] for k in ("report_bytes", "report_sha256_prefix")}
        # The script's own digest of the file it read: these are the bytes it judged.
        if report != {"report_bytes": len(payload), "report_sha256_prefix": hashlib.sha256(payload).hexdigest()[:12]}:
            return {"verdict": "not checked", "why": f"{CHECK_FAILED}: it re-sent other bytes than these"}
    except subprocess.TimeoutExpired:
        return {"verdict": "not checked", "why": f"{CHECK_FAILED}: the check ran past {CONTENT_TIMEOUT_S} s"}
    except OSError as e:
        return {"verdict": "not checked", "why": f"{CHECK_FAILED}: the check did not run ({errno_name(e)})"}
    except (ValueError, KeyError, TypeError):
        return {"verdict": "not checked", "why": f"{CHECK_FAILED}: its output does not parse"}
    return {"verdict": verdict, "why": why, "exit": p.returncode, **report, "blocks": blocks,
            "payload_bytes": len(payload), "verified_bytes": len(payload) if verdict == "content ok" else 0}


def is_real(c):
    """A 110A decode is real only when the re-encode check verified every byte of it ("content ok"
    with verified_bytes equal to payload_bytes). A pass that leaves bytes unchecked
    (CONTENT_PART, CONTENT_PREFIX) is not real."""
    return bool(c.get("verdict") == "content ok" and c.get("payload_bytes")
                and c.get("verified_bytes") == c.get("payload_bytes"))


def burst_result(success, content=None):
    """(result, why) of one burst: success is the decoder's own success flag, content the
    content_check verdict on its bytes, or None when the waveform has no content check. why is
    plain words, never payload or frequency."""
    if not success:
        return NO_DECODE, "found, not decoded"
    if content is None:
        return UNVERIFIED, "modem quality only: no content check for this waveform"
    v = content.get("verdict")
    if is_real(content):
        return REAL, "content check verified every byte"
    if v == "content wrong":
        return CONTENT_WRONG, "content check: " + (content.get("why") or "a checked block does not fit the signal")
    why = content.get("why")
    return UNVERIFIED, f"content check: {v}" + (f" ({why})" if why else "")
