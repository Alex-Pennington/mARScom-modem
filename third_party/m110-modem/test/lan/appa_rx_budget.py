"""m110_lan's choice of equaliser by what the turbo equaliser costs on this host (ctest
appa_rx_budget; docs/m110a-mmse-stream.md, Budget).

m110_lan reads a burst with the MMSE turbo equaliser only where the equaliser's measured cost is
within --rx-mmse-budget, decides at the start of the burst, and logs the choice. A clean 2400S
transmission, which either equaliser decodes, is received four times:

  budget every host meets   --rx-mmse-budget 1000    logged: read with the turbo equaliser
  budget no host meets      --rx-mmse-budget 1e-9    logged: read with the DFE, over the budget
  never                     --rx-mmse-never          logged: read with the DFE (--rx-mmse-never)
  always                    --rx-mmse-always         nothing measured, no line

Every one must deliver the message as sent. No case depends on the speed of the host.

Usage: python3 -I -B test/lan/appa_rx_budget.py --server BUILD/bin/m110_lan --tx BUILD/bin/modem_tx_wav --work DIR
"""
import argparse
import os
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import appa_dte as A  # noqa: E402  the DTE side: packets, CRC, handshake, server process

TURBO = b"read with the turbo equaliser"
DFE_BUDGET = b"read with the DFE: the turbo equaliser costs"
DFE_NEVER = b"read with the DFE (--rx-mmse-never)"


def run(a, tag, wav, extra):
    """The bytes delivered for one transmission, and the server's log."""
    srv = A.Server(a.server, a.work, tag, extra=("--rx-fast",) + extra)
    try:
        d = A.TcpDte(srv.tcp)
        A.handshake(d)
        srv.p.stdin.write(wav)
        srv.p.stdin.close()
        got, end, quiet, carrier = b"", time.time() + 90, None, False
        while time.time() < end and (quiet is None or time.time() < quiet):
            p = d.get(0.2, lambda p: A.is_cmd(0x08)(p) or A.is_cmd(0x00)(p))
            if p is None:
                continue
            pl = A.payload(p)
            if pl[0] == 0x08:
                carrier = carrier or pl[1] == 1
                if pl[1] == 0 and carrier:
                    quiet = time.time() + 1  # NO CARRIER after the burst
            else:
                got += bytes(pl[14:])
        d.close()
    finally:
        srv.stop()
    return got, open(os.path.join(a.work, f"{tag}.log"), "rb").read()


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--server", required=True)
    p.add_argument("--tx", required=True)
    p.add_argument("--work", required=True)
    a = p.parse_args()
    os.makedirs(a.work, exist_ok=True)
    data = A.payload_bytes(600, 68)
    src, out = os.path.join(a.work, "data.bin"), os.path.join(a.work, "tx_2400S.wav")
    open(src, "wb").write(data)
    subprocess.run([a.tx, "--mode", "2400S", src, out], check=True, stdout=subprocess.DEVNULL)
    wav = open(out, "rb").read()
    cases = [("within budget", ("--rx-mmse-budget", "1000"), [TURBO], [DFE_BUDGET, DFE_NEVER]),
             ("over budget", ("--rx-mmse-budget", "1e-9"), [DFE_BUDGET], [TURBO, DFE_NEVER]),
             ("never", ("--rx-mmse-never",), [DFE_NEVER], [TURBO, DFE_BUDGET]),
             ("always", ("--rx-mmse-always",), [], [TURBO, DFE_BUDGET, DFE_NEVER])]
    failed = 0
    for name, extra, want, never in cases:
        got, log = run(a, name.replace(" ", "_"), wav, extra)
        logged = all(w in log for w in want) and not any(n in log for n in never)
        ok = got == data and logged
        failed += not ok
        print(f"{name}: {'PASS' if ok else 'FAIL'}: {len(got)} bytes, {'as sent' if got == data else 'not as sent'}; "
              f"log {'as expected' if logged else 'not as expected'}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
