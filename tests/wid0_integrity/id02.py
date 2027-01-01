# SPDX-License-Identifier: GPL-3.0-or-later
"""Compare native whole-file decode and detector on the same finite samples."""
import json
import math
import re
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import cw05 as c
from cw01_stock import HERE, ROOT, check
from cw02 import build, digest, pin

FILES = c.FILES + ('id02.py',)
RETAINED = '1d71a6e13b64114cdb1ce592ef4580da2e69b60c147de1120883beb2f10defd1'
CASES = [(26125800, 'null')] + [
    (n, mode) for n in range(26125900, 26125904) for mode in ('dual', 'other', 'null')]


def compile_stock(out):
    def transform(source):
        # Remove the builder's instrumented copy. Both paths include upstream headers.
        (out/'m110d/appd_rx.h').unlink()
        base, _ = source.split('    const auto prefix = audio.size();')
        prev = (HERE/'cw05.inc').read_text()
        noise = prev[prev.index('        if (mode == "null"'):prev.index('        if (mode == "full"')]
        save = prev[prev.index('        FILE* f = std::fopen(argv[4], "wb");'):prev.index('    // No exposure')]
        printer = prev[prev.index('    auto print ='):prev.index('    print(0, 0, base);')]
        return base+'    if (argc != 5) return 2;\n    {\n'+noise+save+printer+r"""
    RxOptions opt;
    opt.verbose = (mode == "null");
    const auto begin = thread_ns();
    const auto rx = AppDRx(opt).run(audio, kSampleRate);
    const auto mid = thread_ns();
    long t;
    double metric;
    int status = AppDRx(RxOptions{}).detect(audio, kSampleRate, t, metric);
    const auto stop = thread_ns();
    rusage u{};
    if (getrusage(RUSAGE_SELF, &u)) return 5;
    for (unsigned char x : truth) std::printf("%02x", x);
    std::printf(" %zu %.10f %.10f %d %ld %.10f %lld %lld %ld\n", audio.size(),
                rx.acq_metric, rx.end_sample, status, t, metric,
                mid-begin, stop-mid, u.ru_maxrss);
    print(0, 0, rx);
}
"""
    build(out, transform=transform, sources=FILES)


def audit(n, mode, sha, lines, probes, prior):
    first, second = lines
    truth, size, metric, end, status, lock, best, file_ns, detect_ns, rss = first.split()
    size, status, lock = map(int, (size, status, lock))
    cpu = list(map(int, (file_ns, detect_ns, rss)))
    check(min(size, *cpu) > 0 and all(math.isfinite(float(x)) for x in (metric, end, best)),
          'measurements')
    check(status in (0, 1, 2) and (lock == -1 if status == 0 else 0 <= lock < size), 'detector')
    r = c.parse(second)
    if n == 26125800:
        _, sn, m, waveform, old = prior
        check((sn, m, waveform) == (n, mode, sha) and sha == RETAINED, 'input mismatch')
        check(old[0].split()[0] == truth and c.parse(old[1]) == r, 'stock mismatch')
    if mode == 'null':
        check(not r.attempt or len(probes) == 1, 'missing probe count')
        verdict = 'noise'
    else:
        check(r.ok and (r.wid, r.il, r.k) == (int(mode == 'other'), 1, 7), 'header')
        payload = bytes.fromhex(truth)
        check(len(payload) == 15-n%2, 'payload length')
        exact = r.attempt and r.got == payload and r.end == 8*len(payload)
        verdict = 'M' if not r.eom else 'E' if exact else 'W'
    print(n, mode, verdict, size, r.lock, metric, r.wid, r.attempt, r.data, end,
          probes, r.blocks, len(r.got), r.eom, status, lock, best, *cpu, flush=True)
    if mode != 'null':
        check(verdict == 'E' and status == 1 and lock == r.lock, 'positive control')
    else:
        check(status == 0 and not (r.blocks or r.got or r.eom), 'noise progression')
        if n == 26125800:
            check((r.ok, r.wid, r.il, r.k, r.raw, r.attempt) == (1, 3, 2, 7, 231, 1)
                  and r.data >= size and probes == [1] and float(metric) < .7,
                  'noise mechanism changed')
        else:
            check(not r.ok and not r.attempt, 'fresh false header')
    return cpu


def collect(out, prior, verify):
    key = pin(out, FILES)
    check((out/'pin').read_text() == key, 'changed build')
    seen = set()
    times = []
    for seed, mode in CASES:
        path = out/f'{seed}-{mode}.json'
        if not verify and not path.exists():
            with TemporaryDirectory(dir=out) as temp:
                sample = Path(temp)/'samples'
                proc = subprocess.run([out/'pair', str(seed), mode, '01', sample], check=True,
                                      text=True, capture_output=True, timeout=20)
                probes = list(map(int, re.findall(r'probes tracked: (\d+)', proc.stderr)))
                receipt = [key, seed, mode, digest(sample), proc.stdout.splitlines(), probes]
                tmp = path.with_suffix('.part')
                with tmp.open('x') as f:
                    json.dump(receipt, f)
                tmp.rename(path)
        k, n, label, sha, lines, probes = json.loads(path.read_text())
        check((k, n, label) == (key, seed, mode) and len(bytes.fromhex(sha)) == 32
              and sha not in seen, 'duplicate or stale')
        seen.add(sha)
        times.append(audit(n, label, sha, lines, probes, prior))
    a, b, mem = zip(*times)
    print(len(seen), sum(a), sum(b), max(mem))


if __name__ == '__main__':
    dest = Path(sys.argv[1]).resolve()
    check(not dest.is_relative_to(ROOT), 'external directory required')
    if sys.argv[2] == 'build':
        check(not dest.exists(), 'fresh build required')
        compile_stock(dest)
    else:
        check(sys.argv[3:] in ([], ['--verify']), 'arguments')
        receipt = json.loads((Path(sys.argv[2])/'26125800-null.json').read_text())
        collect(dest, receipt, bool(sys.argv[3:]))
