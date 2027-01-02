"""One message, few full decodes, the same bytes (issue 22; ctest rx_chain_decodes).

ModemTX (modem_tx_wav, 300L or 2400L) -> hfchansim (Watterson poor, a fade that splits the
preamble into many chains) -> I/Q (test/harris/modem.py) -> m110a_rx -v, once as shipped and once
with --all-chains, the reference that decodes every chain of the preamble in full.

Asserts, per row:
  - the same messages: count, mode, success, eom, and the decoded bytes, against the reference;
  - at least MIN_CHAINS preamble chains, so the row is one the repair is for;
  - "full decodes" from the -v line "msg at S s: N full decodes" at most MAX_DECODES per message
    (front chain: step test, first window, whole window; plus --extra-chains 3 chains of the same),
    and fewer than the reference's, which decodes every chain.
stdout fields chains_agreeing (and the quality fields, when an undecoded chain would have been the
best decode of the same bytes) may differ from the reference; the bytes may not.

Usage: python3 -I -B test/rx/chain_decodes.py --tool MODEM_TX_WAV --rx M110A_RX --chan HFCHANSIM --work DIR
           [--rows 300L:18:1,2400L:24:1]     mode:snr dB:seed
"""
import argparse
import os
import random
import re
import subprocess
import sys

import numpy as np
from scipy.io import wavfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "harris"))
import modem  # noqa: E402

MIN_CHAINS = 4
MAX_DECODES = 12            # 4 chains (front + 3) of at most 3 window decodes each
PRESET = "poor"
NBYTES = {"300L": 300, "2400L": 1500}


def payload(mode, seed):
    rng = random.Random(f"chain_decodes/{mode}/{seed}")
    return bytes(rng.randrange(256) for _ in range(NBYTES[mode]))


def make_iq(a, mode, snr, seed):
    tag = f"{mode}_{snr:g}_{seed}"
    binf, wav = (os.path.join(a.work, tag + e) for e in (".bin", ".tx.wav"))
    with open(binf, "wb") as f:
        f.write(payload(mode, seed))
    subprocess.run([a.tool, "--mode", mode, "--lead", "0", "--tail", "0", binf, wav], check=True, capture_output=True)
    sr, x = wavfile.read(wav)
    pin, pout = (os.path.join(a.work, tag + e) for e in (".in.pcm", ".out.pcm"))
    np.concatenate([np.zeros(3 * sr), x.astype(float), np.zeros(8 * sr)]).clip(-32768, 32767).round() \
        .astype("<i2").tofile(pin)
    subprocess.run([a.chan, pin, pout, "--preset", PRESET, "--snr", str(snr), "--seed", str(seed)],
                   check=True, capture_output=True)
    y = np.fromfile(pout, "<i2")
    wavfile.write(wav, sr, y)
    iq = os.path.join(a.work, tag + ".cf32")
    modem.to_iq(wav, iq)
    for f in (binf, wav, pin, pout):
        os.remove(f)
    return iq


def run_rx(a, iq, extra):
    p = subprocess.run([a.rx, "--format", "cf32", "--rate", str(modem.RATE), "--offset", str(int(modem.OFFSET)),
                        "--dial", "0", "-v", *extra, iq], capture_output=True, text=True, timeout=3600)
    msgs, cur = [], None
    for line in p.stdout.splitlines():
        if line.startswith("msg="):
            cur = {k: v.strip('"') for k, v in modem.KV.findall(line)}
            msgs.append(cur)
        elif cur is not None and line.startswith("  hex="):
            cur["hex"] = line.split("=", 1)[1].strip()
    decodes = [int(n) for n in re.findall(r"m110a_rx: msg at [0-9.]+ s: (\d+) full decodes", p.stderr)]
    return msgs, decodes


def row(a, mode, snr, seed):
    iq = make_iq(a, mode, snr, seed)
    msgs, dec = run_rx(a, iq, [])
    ref, rdec = run_rx(a, iq, ["--all-chains"])
    os.remove(iq)
    keys = ("mode", "success", "eom", "bytes", "hex")
    same = len(msgs) == len(ref) and all(all(m.get(k) == r.get(k) for k in keys) for m, r in zip(msgs, ref))
    chains = [int(m.get("preamble_chains", 0)) for m in msgs]
    ok = (bool(msgs) and same and len(dec) == len(msgs) and len(rdec) == len(ref)
          and all(c >= MIN_CHAINS for c in chains)
          and all(d <= MAX_DECODES for d in dec) and all(d < r for d, r in zip(dec, rdec)))
    print(f"{mode} {snr:g} dB seed {seed}: messages {len(msgs)} (reference {len(ref)}), same output {same}, "
          f"chains {chains}, full decodes {dec} (reference {rdec}, bound {MAX_DECODES}) -> "
          f"{'PASS' if ok else 'FAIL'}", flush=True)
    return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tool", required=True)
    ap.add_argument("--rx", required=True)
    ap.add_argument("--chan", required=True)
    ap.add_argument("--work", required=True)
    ap.add_argument("--rows", default="300L:18:1,2400L:24:1")
    a = ap.parse_args()
    os.makedirs(a.work, exist_ok=True)
    ok = True
    for r in a.rows.split(","):
        mode, snr, seed = r.split(":")
        ok &= row(a, mode, float(snr), int(seed))
    print("chain_decodes: all rows pass" if ok else "chain_decodes: FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
