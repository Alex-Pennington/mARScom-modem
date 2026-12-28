#!/usr/bin/env python3
"""Temporary probe: 60 s 75 bps messages through this repository's transmitter and channel simulator,
received by m110_lan built at the base and at the repair.

    chain.py ROOT make MODE SEGMENT...     write ROOT/sig/MODE-SEGMENT.{wav,bin}
    chain.py ROOT recv MODE:SEGMENT...     feed each to both receivers, print one JSON line per build
"""
import json, re, sys, time
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "fix" / "conformance"))
sys.dont_write_bytecode = True
import runner_lib as R          # noqa: E402
import stream_rx                # noqa: E402

FS_SIM = 9600
CHANNEL = ["--snr", "40", "--noise-bw", "3000", "--preset", "awgn", "--foff", "20", "--ppm", "50"]


def pattern(segment):
    """60 s at 75 bps (562 bytes) of the O.153 2^11-1 pattern, first bit in the low bit of each byte."""
    state, bits = 0x7FF, []
    for _ in range(2047):
        bits.append(state >> 10)
        state = ((state << 1) | (((state >> 10) ^ (state >> 8)) & 1)) & 0x7FF
    bits *= 8
    period = bytes(sum(bits[i + k] << k for k in range(8)) for i in range(0, len(bits), 8))
    start = segment * 562 % 2047
    return (period * 2)[start:start + 562]


def seed(mode, segment):
    return 840000 + 100 * ["75S", "75L"].index(mode) + segment


def make(mode, segment):
    d = ROOT / "sig"
    d.mkdir(exist_ok=True)
    stem = f"{mode}-{segment}"
    data, raw, low, chan, out = (d / f"{stem}{x}" for x in (".bin", ".tx.wav", ".low.wav", ".chan.wav", ".wav"))
    data.write_bytes(pattern(segment))
    tools = R.Tools(ROOT / "tools-base")
    r = R._run([tools.require("modem_tx_wav"), "--mode", mode, data, raw])
    if r.returncode:
        raise SystemExit(f"modem_tx_wav: {r.stderr[-300:]}")
    R.convert_wav(raw, low, FS_SIM, remove_src=True)
    R.run_m110d_chan(tools, CHANNEL, seed(mode, segment), low, chan)
    R.convert_wav(chan, out, 48000, remove_src=True)
    low.unlink()


def recv(mode, segment):
    stem = f"{mode}-{segment}"
    sent = (ROOT / "sig" / f"{stem}.bin").read_bytes()
    live = stream_rx._live("live_110a")
    peak = {}
    stop = live.Modem.stop

    def stop_and_measure(self):
        try:
            status = Path(f"/proc/{self.p.pid}/status").read_text()
            peak["kib"] = int(re.search(r"VmHWM:\s+(\d+)", status).group(1))
        except (OSError, AttributeError):
            pass
        stop(self)

    live.Modem.stop = stop_and_measure
    for build in ("base", "fix"):
        work = ROOT / "work" / f"{stem}-{build}"
        work.mkdir(parents=True, exist_ok=True)
        peak.clear()
        t = time.monotonic()
        got, st, _ = stream_rx.receive_serial(R.Tools(ROOT / f"tools-{build}"), ROOT / "sig" / f"{stem}.wav", work, {})
        log = (work / "lan" / "modem.log").read_text(errors="replace")
        hits = re.findall(r"excised_frames=(\d+)", log)
        got = got.read_bytes()
        print(json.dumps(dict(case=f"{mode}/{segment}", build=build, excised=max(map(int, hits), default=0),
                              rx_lines=log.count("[RX M75]"), vmhwm_mib=round(peak.get("kib", 0) / 1024, 1),
                              exact=got == sent, bytes=len(got), eom=st.get("eom"), quality=st.get("quality_db"),
                              mode=st.get("mode_decoded"), wall_s=round(time.monotonic() - t, 1))), flush=True)
    live.Modem.stop = stop


if __name__ == "__main__":
    what = sys.argv[2]
    if what == "make":
        for s in sys.argv[4:]:
            make(sys.argv[3], int(s))
    else:
        for a in sys.argv[3:]:
            mode, s = a.split(":")
            recv(mode, int(s))
