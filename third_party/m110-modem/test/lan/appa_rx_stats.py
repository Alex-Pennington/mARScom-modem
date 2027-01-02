"""m110_lan's per-block receive statistics (ctest appa_rx_stats).

Makes a 600S burst with m110_lan's own transmitter, plays it back as receive audio into a second
m110_lan started with --rx-verdict-fd, and reads what arrives on that socket:

  * one STATS datagram per interleaver block, all before the reception's verdict record, each
    carrying the same packet ID as the verdict (the last data packet's) and at least 64 bytes,
    so a reader that drops records of 64 bytes or more skips them
  * the verdict record itself unchanged: under 64 bytes, ID, verdict byte 1 (accepted), quality
  * as many STATS datagrams as the modem's log has per-block lines, blocks numbered from 0 with no gap
  * a clean signal: zero FEC mismatches in every block, every streamed block above the quality gate,
    the last streamed block flagged last and only that one, and the streamed bytes adding up to
    the message

Usage: python3 -I -B test/lan/appa_rx_stats.py --server BUILD/bin/m110_lan --work DIR
Exit 77 (skipped) when numpy is not installed.
"""
import argparse
import os
import re
import socket
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import appa_dte as A  # noqa: E402
import appa_rx_stream as R  # noqa: E402  (exits 77 without numpy)

np = R.np

STATS = re.compile(rb"STATS id=([0-9a-f]{24}) block=(\d+) of=(\d+) quality_db=(\S+) fec_mismatches=(\S+) "
                   rb"bytes=(\S+) gate=(pass|below|-) last=([01])$")


def read_records(sock):
    out = []
    sock.setblocking(False)
    while True:
        try:
            out.append(sock.recv(512))
        except BlockingIOError:
            return out


def play(a, n, tag):
    """A 600S burst of n bytes through a modem with a verdict socket nobody drains until the end."""
    mine, theirs = socket.socketpair(socket.AF_UNIX, socket.SOCK_DGRAM)
    msg = R.text(n, "STATS")
    # the transmitter: no verdict socket
    tx = A.Server(a.server, a.work, "rxstats_tx_" + tag, ["--rx-fast", "--rx-max", "0"])
    d_tx = A.TcpDte(tx.tcp)
    A.handshake(d_tx)
    try:
        wav = R.make_wav(tx, d_tx, msg, 1)
    finally:
        d_tx.close()
        tx.stop()
    x = np.concatenate([np.zeros(R.FS), wav, np.zeros(10 * R.FS)])

    srv = A.Server(a.server, a.work, "rxstats_rx_" + tag,
                   ["--rx-fast", "--rx-max", "0", "--rx-verdict-fd", str(theirs.fileno())],
                   pass_fds=(theirs.fileno(),))
    theirs.close()
    d = A.TcpDte(srv.tcp)
    try:
        A.handshake(d)
        col = R.Collector(d)
        fd = R.Feeder(srv.p, R.to_pcm(x), {})
        fd.done.wait(len(x) / R.FS + 30)
        time.sleep(3.0)
        col.stop = True
        rx = col.receptions()
        log = R.log_text(srv)
    finally:
        d.close()
        srv.stop()
    records = read_records(mine)
    mine.close()
    return msg, rx, log, records


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--server", required=True)
    ap.add_argument("--work", required=True)
    a = ap.parse_args()
    os.makedirs(a.work, exist_ok=True)
    msg, rx, log, records = play(a, 1200, "short")

    A.check(len(rx) == 1 and rx[0][2] == msg, "A.5.1.2.6", f"the burst is delivered exact ({len(rx)} receptions)")
    stats = [r for r in records if r.startswith(b"STATS ")]
    verdicts = [r for r in records if not r.startswith(b"STATS ")]
    A.check(len(verdicts) == 1, "verdict record", f"one verdict record per reception ({len(verdicts)})")
    A.check(len(verdicts) == 1 and 13 <= len(verdicts[0]) < 64 and verdicts[0][12] == 1, "verdict record",
            "the verdict record is unchanged: under 64 bytes, verdict byte 1 (accepted)"
            f" ({verdicts[0][:13] if verdicts else None!r})")
    A.check(records[-1:] == verdicts[:1], "verdict record", "the verdict record comes after every STATS record")
    A.check(all(len(r) >= 64 for r in stats), "compatibility",
            f"every STATS record is 64 bytes or more, so a reader that drops such records skips it "
            f"(shortest {min(map(len, stats)) if stats else None})")
    parsed = [STATS.match(r) for r in stats]
    A.check(bool(stats) and all(parsed), "STATS format", f"{len(stats)} STATS records, all in the documented form")
    if not (stats and all(parsed)):
        return 1
    fields = [m.groups() for m in parsed]
    ids = {f[0] for f in fields}
    A.check(len(ids) == 1 and verdicts and ids == {verdicts[0][:12].hex().encode()}, "STATS id",
            "every STATS record carries the verdict record's packet ID")
    logged = re.findall(r"rx: burst \d+ block (\d+): block quality", log)
    A.check(len(fields) == len(logged), "per-block count",
            f"{len(fields)} STATS records for {len(logged)} per-block log lines")
    A.check([int(f[1]) for f in fields] == list(range(len(fields))) and {int(f[2]) for f in fields} == {len(fields)},
            "per-block numbering", "blocks numbered from 0 without a gap, each naming the total")
    A.check(all(f[4] == b"0" for f in fields), "clean signal",
            f"zero FEC mismatches in every block ({[f[4].decode() for f in fields]})")
    streamed = [f for f in fields if f[5] != b"-"]
    A.check(len(streamed) >= 2, "per-block count", f"{len(streamed)} streamed blocks")
    A.check(all(f[6] == b"pass" for f in streamed), "clean signal", "every streamed block above the quality gate")
    A.check([f[7] for f in streamed] == [b"0"] * (len(streamed) - 1) + [b"1"], "last flag",
            "the last streamed block, and only it, is flagged last")
    A.check(sum(int(f[5]) for f in streamed) == len(msg), "bytes",
            f"the streamed blocks' bytes add up to the message ({sum(int(f[5]) for f in streamed)} of {len(msg)})")

    # A burst of more than 300 blocks to a reader that drains only at the end: the statistics are
    # truncated (at most 64 records, each naming the burst's full block count in "of"), and the
    # verdict arrives intact, as the last record.
    msg, rx, log, records = play(a, 16000, "long")
    stats = [r for r in records if r.startswith(b"STATS ")]
    verdicts = [r for r in records if not r.startswith(b"STATS ")]
    parsed = [STATS.match(r) for r in stats]
    A.check(len(rx) == 1 and rx[0][2] == msg, "A.5.1.2.6", f"the long burst is delivered exact ({len(rx)} receptions)")
    A.check(len(verdicts) == 1 and 13 <= len(verdicts[0]) < 64 and verdicts[0][12] == 1 and records[-1:] == verdicts,
            "verdict record", f"the verdict arrives intact, last, after {len(stats)} STATS records ({verdicts[:1]!r})")
    A.check(bool(stats) and all(parsed) and len(stats) <= 64, "STATS truncation",
            f"at most 64 STATS records ({len(stats)})")
    total = {int(m.group(3)) for m in parsed if m}
    A.check(len(total) == 1 and min(total) > 300, "STATS truncation",
            f"the records name the burst's full block count, over 300 ({sorted(total)}): the statistics are cut, not the burst")

    print(f"\n{A.PASSED}/{A.PASSED + A.FAILED} receive statistics checks passed")
    return 0 if A.FAILED == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
