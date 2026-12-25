"""m110_lan's verdict on a transmission that stops before its EOM (ctest appa_rx_cutoff).

MIL-STD-188-110A 5.3.2.3.7.1: the EOM ends the message. A transmission cut off before it has
delivered bytes that are right as far as they go, and Appendix A must still end the delivery
with a LAST packet (A.5.1.2.6 step 6), so only the private verdict record (--rx-verdict-fd) can
say the message is not whole: verdict 5 (no EOM) instead of 1 (accepted).

Each case makes a transmission of two full interleaver blocks of data with m110_lan's own
transmitter, so the EOM and the flush are the third block. Four copies go into one modem's
receive input, 30 dB over band-limited noise, unpaced:
  whole     the transmission as sent: the message exact, verdict 1
  mid       cut halfway through the second data block: the first block's bytes, verdict 5
  boundary  cut where the second data block ends: both blocks' bytes, verdict 5
  eom       cut a quarter into the block that holds the EOM: both blocks' bytes, verdict 5

Cases: 600S, 1200S and 2400S under the MMSE turbo equaliser (the default) and under the DFE
(--rx-short-dfe), and 600L (MMSE).

Usage: python3 -I -B test/lan/appa_rx_cutoff.py --server BUILD/bin/m110_lan --work DIR [--cases 600S,600S:dfe,...]
Exit 77 (skipped) when numpy is not installed.
"""
import argparse
import os
import socket
import sys
import threading
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import appa_dte as A  # noqa: E402
import appa_rx_stream as R  # noqa: E402  exits 77 without numpy

np = R.np
FS = R.FS
ACCEPTED, NO_EOM = 1, 5
CUTS = (("whole", None), ("mid", 1.5), ("boundary", 2.0), ("eom", 2.25))  # in interleaver blocks of data
GAP_S = 8.0  # silence after each transmission: a cut one ends by its level


def receptions(d, count, timeout):
    """[(data, orders, last packet ID)] of the first count receptions that end with NO CARRIER."""
    out, cur = [], None
    end = time.time() + timeout
    while len(out) < count and time.time() < end:
        p = d.get(0.5, lambda p: A.is_cmd(0x08)(p) or A.is_cmd(0x00)(p))
        if p is None:
            continue
        pl = A.payload(p)
        if pl[0] == 0x08 and pl[1] == 1:
            cur = [b"", [], None]
        elif pl[0] == 0x08 and cur is not None:
            out.append(tuple(cur))
            cur = None
        elif pl[0] == 0x00 and cur is not None:
            cur[0] += bytes(pl[14:])
            cur[1].append(pl[1])
            cur[2] = bytes(pl[2:14])
    return out


def run_case(a, mode, dfe):
    name = mode + (" DFE" if dfe else " MMSE")
    tag = "cut_" + mode + ("_dfe" if dfe else "")
    rate, long_il = int(mode[:-1]), mode.endswith("L")
    block_s = 4.8 if long_il else 0.6
    block_bytes = int(rate * block_s) // 8
    msg = A.payload_bytes(2 * block_bytes, rate + long_il)
    gen, dg = R.start(a, tag + "_tx", ["--mode", mode])
    try:
        w = R.make_wav(gen, dg, msg, 1)
    finally:
        dg.close()
        gen.stop()
    data0 = int((R.LEAD_S + (4.8 if long_il else 0.6)) * FS)  # first data symbol: lead, then the preamble
    parts = [np.zeros(2 * FS)]
    for _, blocks in CUTS:
        x = w.copy()
        if blocks is not None:
            x[data0 + int(blocks * block_s * FS):] = 0
        parts += [x, np.zeros(int(GAP_S * FS))]
    sig = np.concatenate(parts)
    pcm = R.to_pcm(sig + R.band_noise(len(sig), 30.0, 51))

    ours, theirs = socket.socketpair(socket.AF_UNIX, socket.SOCK_DGRAM)
    ours.setblocking(False)
    extra = ["--rx-fast", "--rx-verdict-fd", str(theirs.fileno())] + (["--rx-short-dfe"] if dfe else [])
    srv = A.Server(a.server, a.work, tag, extra, pass_fds=(theirs.fileno(),))
    theirs.close()
    d = A.TcpDte(srv.tcp)
    try:
        A.handshake(d)
        threading.Thread(target=lambda: srv.p.stdin.write(pcm) and srv.p.stdin.flush(), daemon=True).start()
        rx = receptions(d, len(CUTS), 60 + 4 * len(sig) / FS)
        verdicts = {}
        while True:
            try:
                record = ours.recv(64)
            except BlockingIOError:
                break
            if len(record) >= 13:
                verdicts[record[:12]] = record[12]
    finally:
        d.close()
        srv.stop()
        ours.close()

    if not A.check(len(rx) == len(CUTS), "A.5.1.2.6", f"{name}: {len(CUTS)} transmissions, {len(rx)} receptions"):
        return
    for (cut, blocks), (data, orders, last_id) in zip(CUTS, rx):
        verdict = verdicts.get(last_id)
        ended = orders[-1:] in ([2], [4])  # FIRST_AND_LAST or LAST
        if blocks is None:
            A.check(data == msg and ended and verdict == ACCEPTED, "5.3.2.3.7.1",
                    f"{name} whole: the message exact with its EOM is accepted "
                    f"({len(data)} of {len(msg)} bytes, verdict {verdict})")
            continue
        want = int(blocks) * block_bytes
        A.check(data == msg[:want] and ended, "A.5.1.2.6 step 6, A.5.1.2.8.2.2",
                f"{name} cut at {blocks} blocks ({cut}): the {want} bytes of the whole blocks received are "
                f"delivered and the delivery ends with LAST ({len(data)} bytes, orders {orders})")
        A.check(verdict == NO_EOM, "5.3.2.3.7.1",
                f"{name} cut at {blocks} blocks ({cut}): not accepted as a complete message "
                f"(verdict {verdict}, want {NO_EOM}: no EOM)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--server", required=True)
    ap.add_argument("--work", required=True)
    ap.add_argument("--cases", default="600S,1200S,2400S,600S:dfe,1200S:dfe,2400S:dfe,600L")
    a = ap.parse_args()
    os.makedirs(a.work, exist_ok=True)
    for case in a.cases.split(","):
        mode, _, eq = case.partition(":")
        print(f"--- {case}", flush=True)
        run_case(a, mode, eq == "dfe")
    print(f"\n{A.PASSED}/{A.PASSED + A.FAILED} cut-off transmission checks passed")
    return 0 if A.FAILED == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
