# SPDX-License-Identifier: GPL-3.0-or-later
"""The live-station receive path of the conformance runner (run_line.py --rx-path stream).

The file path decodes the channel's output with the file decoders (m110a_rx on IQ, appc_rx and
m110d_rx on a WAV). The stations decode the same audio live, with different receivers, fed 48 kHz
PCM as the RTP loop feeds it. This module drives those receivers the way the station tools do and
returns what receive() returns for the file path: (file of the bytes delivered, status dict,
command list). Scoring, the pass line and the EOM rules stay in runner_lib.

  serial (110A/110B Table XX rows)  tools/live_110a.py Modem: `m110_lan --rx-in - --rx-fast --rx-max 0
                                    --bind 127.0.0.1 ...` (no --rx-110d: Appendix D has its own unit),
                                    raw s16le 48 kHz on stdin in 10 ms pieces, the delivery read through
                                    the Appendix A DTE (live_110a.Dte), as live_110a.run reads it
  Appendix C                        `appc_rx --stream-48k --out-dir D`, raw s16le 48 kHz on stdin
  Appendix D                        `m110d_rx --stream -v`, WAV header with a zero data length, then the
                                    audio brought to 8 kHz by live_110d.Audio, in its 100 ms pieces,
                                    stdout and stderr in one pipe, read by live_110d.ModemOutput

The code of tools/live_110a.py and tools/live_110d.py is imported, not copied, except the few lines
of live_110a.run's DTE handler (burst start, data, end), which are a closure there.

Pacing: the input goes in as fast as the receiver takes it (m110_lan with --rx-fast). `pace` is a
multiple of real time (1.0 = the audio's own rate, 0 = unpaced) for checking that a receiver gives
the same result at that speed.
"""
import json
import os
import random
import select
import socket
import subprocess
import sys
import threading
import time
from pathlib import Path

import numpy as np

import runner_lib as R

TOOLS_DIR = R.REPO / "tools"
STREAM_RATE = 48000                 # live_110a.RATE: the station's RTP stream
PIECE = 480                         # samples per piece: one 10 ms RTP packet, as live_110a feeds m110_lan
QUIET_S = 3.0                       # serial: no DTE traffic this long after the input ended, no burst open
STREAM_TAIL_S = 2.0                 # zeros after the audio: a live stream does not end with the burst. The stream
                                    # receivers hold back the last part of the input (live_110d.Audio drops up to
                                    # 102 ms, m110d_rx needs the burst's end level), so a feed that stops with the
                                    # burst loses its EOM. Recorded in the record as rx_stream.tail_s
SETUP_S = 20.0                      # serial: the DTE has this long to come up before the input starts


def _live(name):
    """tools/live_110a.py or live_110d.py as a module (the station tool's own code)."""
    if str(TOOLS_DIR) not in sys.path:
        sys.path.insert(0, str(TOOLS_DIR))
    try:
        if name == "live_110d":
            return _import_without_scipy(name)
        return __import__(name)
    except ImportError as e:
        raise R.RunError(f"stream path: cannot import tools/{name}.py: {e}")


def _import_without_scipy(name):
    """tools/live_110d.py as a module, with its one scipy call, `resample_poly`, served by the
    runner's own `R.resample_poly`. The station's tool takes it from scipy.signal, and the runner has no
    scipy (a bundle carries NumPy 2, which the system scipy 1.x cannot load, and a cluster worker has no
    scipy). The two give the same bits: scipy 1.11.4 on NumPy 1.26.4 and scipy 1.14.1 on NumPy 2.1.3
    against `R.resample_poly`, in live_110d.Audio's call (1 to 6 on 4920 s16 samples as float64), match
    on every output value (conformance/README.md). The stand-in is in `sys.modules` only for the import:
    live_110d keeps the function it bound and nothing else sees the stand-in."""
    import types
    absent = object()
    saved = {k: sys.modules.get(k, absent) for k in ("scipy", "scipy.signal")}
    sp, sg = types.ModuleType("scipy"), types.ModuleType("scipy.signal")
    sg.resample_poly = R.resample_poly
    sp.signal, sp.__path__ = sg, []
    sys.modules["scipy"], sys.modules["scipy.signal"] = sp, sg
    try:
        return __import__(name)
    finally:
        for k, v in saved.items():
            if v is absent:
                sys.modules.pop(k, None)
            else:
                sys.modules[k] = v


def pcm_pieces(path, pace=0.0):
    """The 48 kHz mono WAV `path` as bytes of s16le, PIECE samples at a time. pace > 0 holds the
    pieces to that multiple of real time."""
    w = R.Wav(path)
    if w.fs != STREAM_RATE:
        raise R.RunError(f"stream path: input is {w.fs} Hz, the station's stream is {STREAM_RATE} Hz")
    t0, sent = time.monotonic(), 0
    step = 1 << 16
    for s in range(0, w.n, step):
        x = w.read(s, s + step)
        for i in range(0, len(x), PIECE):
            if pace > 0:
                wait = t0 + sent / STREAM_RATE / pace - time.monotonic()
                if wait > 0:
                    time.sleep(wait)
            piece = x[i:i + PIECE]
            sent += len(piece)
            yield piece.astype("<i2").tobytes()
    zero = bytes(2 * PIECE)
    for _ in range(int(STREAM_TAIL_S * STREAM_RATE) // PIECE):
        if pace > 0:
            sent += PIECE
            wait = t0 + sent / STREAM_RATE / pace - time.monotonic()
            if wait > 0:
                time.sleep(wait)
        yield zero


def _free_base():
    """A port P with P, P+1 (TCP) and P+2 (UDP) free on 127.0.0.1; m110_lan takes the three."""
    for _ in range(200):
        p = random.randrange(20000, 60000)
        socks = []
        try:
            for i, kind in enumerate((socket.SOCK_STREAM, socket.SOCK_STREAM, socket.SOCK_DGRAM)):
                s = socket.socket(socket.AF_INET, kind)
                socks.append(s)
                s.bind(("127.0.0.1", p + i))
            return p
        except OSError:
            continue
        finally:
            for s in socks:
                s.close()
    raise R.RunError("stream path: no free port triple for m110_lan")


# ---------------------------------------------------------------- serial: m110_lan

class _Bursts:
    """The Appendix A receive events of live_110a.run's on_modem, kept as a list of bursts."""

    def __init__(self, live):
        self.L, self.done, self.cur = live, [], None
        self.last_event = time.monotonic()

    def event(self, cmd, p):
        L = self.L
        self.last_event = time.monotonic()
        if cmd == L.C_CARRIER and len(p) >= 9:
            import struct
            state, rate, bf = p[0], struct.unpack_from("!I", p, 1)[0], struct.unpack_from("!I", p, 5)[0]
            if state == 1:
                self.cur = {"rate": rate, "bf": bf, "data": bytearray(), "last": False, "packet_id": None,
                            "chunks": 0}
            elif self.cur is not None:
                self.done.append(self.cur)
                self.cur = None
        elif cmd == L.C_DATA_TRANSFER and len(p) >= 13 and self.cur is not None:
            order, data = p[0], p[13:]
            self.cur["data"] += data
            self.cur["packet_id"] = bytes(p[1:13])
            self.cur["chunks"] += 1
            if order in (L.ORDER_FIRST_AND_LAST, L.ORDER_LAST):
                self.cur["last"] = True


def receive_serial(tools, sig, work, timing, pace=0.0):
    L = _live("live_110a")
    lan = tools.require("m110_lan")
    mdir = work / "lan"
    mdir.mkdir(exist_ok=True)
    modem = None
    for attempt in range(5):
        port = _free_base()
        modem = L.Modem(str(lan), port, str(mdir), rx_110d=False)
        time.sleep(0.3)
        if modem.p.poll() is None:
            break
        modem.stop()
        modem = None
    if modem is None:
        raise R.RunError("stream path: m110_lan would not start (ports)")
    log = mdir / "modem.log"
    dte = L.Dte(port)
    bursts = _Bursts(L)
    try:
        # the DTE comes up before any audio goes in (A.5.1.1 setup); the station's loop retries every second
        t_end = time.monotonic() + SETUP_S
        while not dte.up:
            if modem.p.poll() is not None:
                raise R.RunError(f"m110_lan exited {modem.p.returncode} before the DTE came up")
            if time.monotonic() > t_end:
                raise R.RunError("stream path: the Appendix A DTE did not come up")
            if dte.sock is None:
                try:
                    dte.connect()
                except OSError:
                    dte.close()
                    time.sleep(0.2)
                    continue
            r, _, _ = select.select([dte.sock], [], [], 0.1)
            if r:
                for cmd, p in dte.read():
                    bursts.event(cmd, p)
            dte.keepalive()
        # the writer thread of live_110a.Modem drops blocks when its queue is full (right for RTP, wrong
        # for a scored run), so the pieces go straight to the child's stdin from a thread of ours
        fed = threading.Event()
        err = []

        def feed():
            try:
                for b in pcm_pieces(sig, pace):
                    modem.p.stdin.write(b)
                modem.p.stdin.flush()
            except (BrokenPipeError, ValueError, OSError) as e:
                err.append(e)
            finally:
                try:
                    modem.p.stdin.close()
                except OSError:
                    pass
                fed.set()

        threading.Thread(target=feed, daemon=True).start()
        signal_s = R.Wav(sig).n / STREAM_RATE
        deadline = time.monotonic() + max(600.0, 20 * signal_s) + 600
        while True:
            R._check_mon()
            if modem.p.poll() is not None:
                raise R.RunError(f"m110_lan exited {modem.p.returncode}")
            if time.monotonic() > deadline:
                raise R.RunError("stream path: m110_lan did not finish")
            r, _, _ = select.select([dte.sock], [], [], 0.1)
            try:
                if r:
                    for cmd, p in dte.read():
                        bursts.event(cmd, p)
                dte.keepalive()
            except (ConnectionError, OSError) as e:
                raise R.RunError(f"stream path: the DTE socket went down: {e}")
            if (fed.is_set() and bursts.cur is None and b"input ended" in log.read_bytes()
                    and time.monotonic() - bursts.last_event >= QUIET_S):
                break
        if err:
            raise R.RunError(f"stream path: could not feed m110_lan: {err[0]}")
        all_b = bursts.done + ([bursts.cur] if bursts.cur else [])
        got = work / "got.bin"
        data_b = [b for b in all_b if b["data"]]
        best = None
        for b in data_b:                        # the first of the longest wins, as for the file path
            if best is None or len(b["data"]) > len(best["data"]):
                best = b
        st = {"messages": len(data_b), "bursts_seen": len(all_b)}
        if best:
            verdict, quality, preamble_mode, _ = modem.result(best["packet_id"])
            mode, _il = L.mode_of(best["rate"], best["bf"])
            st.update(acquired=True, eom=best["last"], success=best["last"], mode_decoded=mode,
                      quality_db=None if quality is None else f"{quality:g}", modem_verdict=verdict)
            got.write_bytes(bytes(best["data"]))
        else:
            st.update(acquired=False, eom=False, success=False)
            got.write_bytes(b"")
        cmd = list(modem.argv)
    finally:
        dte.close()
        modem.stop()
    return got, st, cmd


# ---------------------------------------------------------------- Appendix C: appc_rx

def receive_appc(tools, sig, work, timing, pace=0.0):
    out = work / "appc_out"
    out.mkdir(exist_ok=True)
    cmd = [tools.require("appc_rx"), "--stream-48k", "--out-dir", out]
    so = work / "rx.out"
    rc, tail = R._run_to(cmd, so, blocks=pcm_pieces(sig, pace))
    if rc:
        raise R.RunError(f"appc_rx --stream-48k exit {rc}: {tail}")
    rows = []
    for line in so.read_text(errors="replace").splitlines():
        if line.startswith("{"):
            rows.append(json.loads(line))
    so.unlink()
    bursts = [b for b in rows if b.get("type") == "burst"]
    got = work / "got.bin"
    files = sorted(out.glob("stream_b*.bin"))      # the stream decoder writes a payload only for a clean burst
    pick = files[0] if len(files) == 1 else (max(files, key=lambda q: q.stat().st_size) if files else None)
    if pick:
        os.replace(pick, got)
    else:
        got.write_bytes(b"")
    b0 = None
    if pick:
        b0 = next((b for b in bursts if b.get("payload_file") and Path(b["payload_file"]).name == pick.name), None)
    b0 = b0 or (bursts[0] if bursts else None)
    st = {"messages": len(bursts), "acquired": bool(bursts), "eom": bool(b0 and b0.get("eom")),
          "mode_decoded": b0.get("mode") if b0 else None, "success": bool(b0 and b0.get("eom")),
          "station_delivers": bool(b0 and b0.get("clean") and b0.get("eom") and pick)}
    if b0:     # why a burst was or was not delivered: the stream decoder writes a payload only for a clean one
        st["burst"] = {k: b0.get(k) for k in ("clean", "bytes", "end_reason", "reencode_errors", "reencode_compared")}
        st["burst"]["block_snr_db_min"] = min(b0["block_snr_db"]) if b0.get("block_snr_db") else None
        st["burst"]["block_soft_ber_max"] = max(b0["block_soft_ber"]) if b0.get("block_soft_ber") else None
    for f in files:
        f.unlink(missing_ok=True)
    return got, st, [str(c) for c in cmd]


# ---------------------------------------------------------------- Appendix D: m110d_rx

def _appd_blocks(sig, pace, L):
    audio = L.Audio()
    yield L.HEADER
    for b in pcm_pieces(sig, pace):
        yield from audio.push(b)


def receive_appd(tools, sig, work, timing, pace=0.0):
    try:
        L = _live("live_110d")
        from modem_payload import unescape_110d
    except R.RunError:
        raise
    except Exception as e:
        raise R.RunError(f"stream path: cannot load tools/live_110d.py: {type(e).__name__}: {e}")
    cmd = [tools.require("m110d_rx"), "--stream", "-v"]
    so = work / "rx.out"
    with open(so, "wb") as fo:                  # stdout and stderr in one pipe, as live_110d runs it
        p = subprocess.Popen([str(c) for c in cmd], stdin=subprocess.PIPE, stdout=fo, stderr=subprocess.STDOUT)
        try:
            for b in _appd_blocks(sig, pace, L):
                p.stdin.write(b)
        except BrokenPipeError:
            pass
        finally:
            try:
                p.stdin.close()
            except BrokenPipeError:
                pass
        rc = p.wait()
    R._check_mon()
    if rc:
        raise R.RunError(f"m110d_rx --stream exit {rc}: {so.read_bytes()[-300:].decode('utf-8', 'replace')}")
    out, msgs = L.ModemOutput(), []
    with open(so, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            for fields, _lines, _skipped in out.read(chunk):
                msgs.append(fields)
    so.unlink()
    acq = [m for m in msgs if m.get("acquired") == "1" and m.get("wid_checksum") == "ok"]
    got = work / "got.bin"
    best = None
    for m in acq:                               # a payload decoded and delivered; the first of the longest
        if m.get("payload") == "decoded" and m.get("text") is not None:
            data = unescape_110d(m["text"])
            if best is None or len(data) > len(best[1]):
                best = (m, data)
    got.write_bytes(best[1] if best else b"")
    m0 = best[0] if best else (acq[0] if acq else {})
    st = {"messages": len(acq), "acquired": bool(acq), "eom": m0.get("eom") == "1", "success": m0.get("eom") == "1",
          "mode_decoded": f"WID{m0.get('wid')} {m0.get('interleaver')}" if acq else "WIDNone None",
          "station_delivers": bool(best and m0.get("dcd") == "1"), "end_reason": m0.get("end_reason")}
    return got, st, [str(c) for c in cmd]


def receive_stream(plan, tools, sig, work, timing, pace=0.0):
    """Decode the 48 kHz WAV `sig` as the station does. Returns (got file, status dict, command list)."""
    t0 = time.monotonic()
    fam = plan["family"]
    fn = {"serial": receive_serial, "appc": receive_appc, "appd": receive_appd}[fam]
    got, st, cmd = fn(tools, sig, work, timing, pace)
    timing["rx_s"] = time.monotonic() - t0
    return got, st, cmd
