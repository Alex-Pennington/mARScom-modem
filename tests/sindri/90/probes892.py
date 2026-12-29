"""Account for the initial stream quality span on two intact 150S payloads."""
from hashlib import sha256
from math import log10
from pathlib import Path
from random import Random
import re
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory

PIN = '8441166b4dd64f29d19ceba52734959649945981'
OBS = 'e42a1b511216d8233ffad4e7c3cb877824d375648396139f0c98bd0909422d0e'
ANCHOR = '        const size_t nb = std::min((msg_frames + S.bf - 1) / S.bf, record_blocks(result.data.size()));'
TRACE = r"""
        for (const auto &f : S.eq.probe_frames)
            if (f[0] <= QUALITY_SPAN_SYMBOLS)
                std::fprintf(stderr, "P892 %.17g %.17g %.17g %.9g\n",
                             f[0], f[1], f[2], double(result.quality_db));
"""


def build(tmp, workload):
    observer = workload/'observe.py'
    assert sha256(observer.read_bytes()).hexdigest() == OBS
    with subprocess.Popen(['git', 'archive', PIN, 'third_party/m110-modem'],
                          stdout=subprocess.PIPE) as git:
        with tarfile.open(fileobj=git.stdout, mode='r|') as archive:
            archive.extractall(tmp, filter='data')
        assert git.wait() == 0
    root = tmp/'third_party/m110-modem'
    subprocess.run([sys.executable, '-I', observer], cwd=root, check=True)
    flags = ['g++', '-std=c++17', '-O2', '-ffp-contract=off', '-pthread',
             '-I.', '-Isrc', '-D_USE_MATH_DEFINES']
    for name in ('modem_rx', 'trial'):
        unit = root/'api'/(name+'.cpp')
        source = unit.read_text()
        assert source.count(ANCHOR) == 1
        unit.write_text(source.replace(ANCHOR, TRACE+ANCHOR))
        subprocess.run([*flags, unit, 'test/rx/stream_vs_whole.cpp', '-o', tmp/name],
                       check=True, cwd=root)


def receive(tmp, name, truth):
    res = subprocess.run([tmp/name, '--chunk', '480', '--expect', 'in', '--dump', 'out',
                          'tx.wav'], cwd=tmp, capture_output=True, text=True, check=True)
    assert 'fallback=1' not in res.stdout and 'seq_s=1' in res.stdout
    h = dict(re.findall(r'(\w+)=(\S+)', next(s for s in res.stdout.splitlines()
                                           if s.startswith('file='))))
    assert all(h[k] == '1' for k in ('stream_ok', 'stream_exact', 'blocks_pass',
                                       'blocks_exact', 'stream_eom', 'whole_exact'))
    assert (tmp/'out.stream.bin').read_bytes() == truth
    rows = [list(map(float, s.split()[1:])) for s in res.stderr.splitlines()
            if s.startswith('P892 ')]
    gates = [s.split()[1:] for s in res.stderr.splitlines() if s.startswith('GATE ')]
    assert len(gates) == 22 and gates[-1][-1] == '1920'
    assert all(float(g[3]) == 1.5 and float(g[5]) == .5 for g in gates)
    ends, err, ref, q = zip(*rows)
    assert list(ends) == list(range(40, 1361, 40)), ends  # final two carry boundary probes
    assert len(set(q)) == 1 and abs(10*log10(sum(ref)/sum(err))-q[0]) < 1e-5
    assert abs(float(h['stream_q'])-q[0]) <= .0051
    print(name, q[0], sum(ref), sum(err), 'first', err[0], flush=True)
    return err, ref


def run(tmp, bundle):
    for seed in (8030101, 8920101):
        truth = Random(seed).randbytes(240)
        (tmp/'in').write_bytes(truth)
        subprocess.run([bundle/'tx', '--mode', '150S', '--lead', '0.5', '--tail', '1.0',
                        'in', 'tx.wav'], cwd=tmp, check=True, capture_output=True)
        stock, ref = receive(tmp, 'modem_rx', truth)
        trial, check = receive(tmp, 'trial', truth)
        assert ref == check
        excess = [b-a for a,b in zip(stock, trial, strict=True)]
        print(seed, 'net shares', [(k, sum(excess[:k])/sum(excess)) for k in (1,2,4,8,16)],
              'largest frame', excess.index(max(excess))+1, flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as folder:
        work = Path(folder)
        build(work, Path(sys.argv[1]).resolve())
        run(work, Path(sys.argv[2]).resolve())
