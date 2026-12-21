#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Run one conformance table row end to end and write its record (plan Step 3).

  run_line.py ROW-ID [--seconds S | --bits N] [--data-seed N] [--chan-seed N]
              [--sim m110d_chan|codec2] [--precheck zero|known-bad] [--out DIR] [--max-rss-mb MB]
              [--progress PATH] [--modem-commit SHA] [--no-git-metadata]
              [--rx-path file|stream] [--stream-pace X]

Exit 0 pass, 1 fail, 2 run error, 3 gap (no TX/RX path or no channel for the row).
With --precheck the exit code says whether the pre-check is satisfied (zero: no errors;
known-bad: the line failed).
"""
import argparse
import json
import signal
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import runner_lib as R


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("row_id")
    g = p.add_mutually_exclusive_group()
    g.add_argument("--seconds", type=float, help="signal length; a short run is not a conformance pass")
    g.add_argument("--bits", type=int, help="bits to send (rounded down to a multiple of 8)")
    p.add_argument("--data-seed", type=int, default=1)
    p.add_argument("--chan-seed", type=int, default=1)
    p.add_argument("--sim", choices=sorted(R.SIM_FS), default="m110d_chan")
    p.add_argument("--rx-path", choices=R.RX_PATHS, default="file",
                   help="file: the file decoders (default; records unchanged). stream: the station's live "
                        "receivers (m110_lan, appc_rx --stream-48k, m110d_rx --stream) fed the same channel "
                        "output as 48 kHz PCM; the record gains rx_path and its name the suffix __stream")
    p.add_argument("--stream-pace", type=float, default=0.0, metavar="X",
                   help="stream path: feed at X times real time (default 0: as fast as the receiver takes it)")
    p.add_argument("--precheck", choices=["zero", "known-bad"])
    p.add_argument("--snr-offset", type=float, help="known-bad: one fixed step this many dB below the row's SNR "
                   "(default: steps of 10, 20, 30 dB until the row fails)")
    p.add_argument("--build", help="build dir made by build.sh (default $CONF_BUILD or ./build)")
    p.add_argument("--out", help="record directory (default conformance/runs, not committed)")
    p.add_argument("--work", help="scratch directory for audio (default SCRATCH/work)")
    p.add_argument("--scratch", help="where codec2 is fetched (default $CONF_SCRATCH or ./.scratch)")
    p.add_argument("--keep", action="store_true", help="keep the work directory")
    p.add_argument("--max-rss-mb", type=float,
                   help="fail the run (exit 2, a run error) when the row's peak resident memory, all its "
                        "processes together, goes over this; the peak is recorded either way")
    p.add_argument("--progress", metavar="PATH",
                   help="rewrite this JSON file about every 10 s with the stage, seconds run and bits scored "
                        "so far of the expected total (written atomically)")
    p.add_argument("--modem-commit", metavar="SHA",
                   help="full commit id of the modem source being run. Written to modem.commit. In a git "
                        "checkout it must equal `git rev-parse HEAD` (the run refuses otherwise); a bundle "
                        "has no .git, so it is the only record of the commit there")
    p.add_argument("--no-git-metadata", action="store_true",
                   help="make no git call at all (commit, dirty flag): modem.commit is --modem-commit or "
                        "\"\", tree_dirty is false. For a host with no git installed")
    a = p.parse_args(argv)
    # a stop from batch.py ends the row cleanly: the work directory goes, the exit code is 143
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))
    try:
        rec, code = R.run_line(a.row_id, seconds=a.seconds, bits=a.bits, data_seed=a.data_seed,
                               chan_seed=a.chan_seed, sim=a.sim, precheck=a.precheck, build=a.build,
                               out=a.out, work=a.work, keep=a.keep, snr_offset=a.snr_offset,
                               scratch=a.scratch, max_rss_mb=a.max_rss_mb, progress=a.progress,
                               modem_commit=a.modem_commit, git_metadata=not a.no_git_metadata,
                               rx_path=a.rx_path, stream_pace=a.stream_pace)
    except R.Gap as e:
        print(f"{a.row_id}: GAP: {e}", file=sys.stderr)
        return R.EXIT_GAP
    except (R.RunError, OSError, ValueError) as e:
        print(f"{a.row_id}: RUN ERROR: {e}", file=sys.stderr)
        return R.EXIT_ERROR
    pc = rec.get("precheck")
    print(f"{rec['row_id']} {rec['record_class']}{' [stream]' if rec.get('rx_path') == 'stream' else ''} {rec['result'].upper()} "
          f"errors={rec['bit_errors']}/{rec['bits_sent']} max={rec['pass_line']['max_errors']} "
          f"signal_s={rec['duration']['signal_s']} compute_s={rec['run_time']['compute_s']} "
          f"peak_rss_mb={rec['run_time'].get('memory', {}).get('peak_mb')}"
          + (f" precheck_{pc['kind']}={'ok' if pc['satisfied'] else 'NOT-SATISFIED'}" if pc else "")
          + (f" offset_db={pc['offset_db']:g} steps={len(pc['steps'])}" if pc and "steps" in pc else "")
          + f"\n  record: {rec['_path']}")
    return code


if __name__ == "__main__":
    sys.exit(main())
