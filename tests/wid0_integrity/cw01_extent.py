# SPDX-License-Identifier: GPL-3.0-or-later
"""Longer noise with the same prefix. Neither force nor retain acquisition."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

import cw01_noise_trace as trace
from cw01_stock import build, check

SEEDS = (26124703, 26124704)


def collect(out):
    for seed in SEEDS:
        for mode in ('null', 'nullcw'):
            path = out/f'{mode}-{seed}.json'
            if path.exists():
                continue
            order = '10' if (seed+int(mode == 'nullcw'))%2 else '01'
            with TemporaryDirectory(dir=out) as tmp:
                short = Path(tmp)/'reference'
                long = Path(tmp)/'wave'
                args = [out/'check', str(seed), mode]
                # Short path is generation only. Reuse the original receiver results.
                subprocess.run(args+['-', short], timeout=8, check=True)
                proc = subprocess.run(args+[order, long, 'long-noise'], capture_output=True,
                                      check=True, text=True, timeout=40)
                before, audio = short.read_bytes(), long.read_bytes()
                check(audio.startswith(before) and len(audio)-len(before) == 12*9600*8,
                      'changed prefix or length')
                raw = proc.stderr.splitlines()
                check(len(raw) == 4, 'diagnostics')
                row = [seed, mode, hashlib.sha256(audio).hexdigest(), proc.stdout.splitlines(), raw[::2]]
                record = [row, raw[1::2], hashlib.sha256(before).hexdigest()]
                temp = Path(tmp)/'record'
                temp.write_text(json.dumps(record))
                temp.rename(path)


def inspect(seed, mode, record, original):
    row, extent, prefix = record
    check(len(extent) == 2, 'extent coverage')
    if seed == SEEDS[0]:
        check(original[:3] == [seed, mode, prefix], 'original waveform')
    both = trace.inspect_row(seed, mode, row)
    for i, (extra, fields) in enumerate(zip(sorted(extent), both, strict=True)):
        name, tag, size, total, time, preamble, start = extra.split()
        check(name == 'extent' and tag == str(i), 'extent order')
        check(int(total)-int(size) == 12*9600, 'duration')
        fields.update(prefix_samples=int(size), total_samples=int(total), acq_time=float(time),
                      preamble=float(preamble), data_start=float(start))
    return both


def report(out, originals):
    for seed in SEEDS:
        for mode in ('null', 'nullcw'):
            name = f'{mode}-{seed}.json'
            record = json.loads((out/name).read_text())
            short = json.loads((originals/name).read_text()) if seed == SEEDS[0] else None
            print(seed, mode, json.dumps(inspect(seed, mode, record, short), sort_keys=True))


if __name__ == '__main__':
    directory, originals = (Path(p).resolve() for p in sys.argv[1:])
    build(directory)
    collect(directory)
    report(directory, originals)
