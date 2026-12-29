"""Move a known synthetic amplitude discontinuity to test the probe-error mechanism."""
from pathlib import Path
from random import Random
import subprocess
import sys
from tempfile import TemporaryDirectory

from probes892 import build, receive


def shifted(tmp, start=240):
    root = tmp/'third_party/m110-modem'
    src = (root/'api/trial.cpp').read_text()
    anchor = 'for (auto& v:trial) v *= 2.f;'
    assert src.count(anchor) == 1
    path = root/'api/shifted.cpp'
    path.write_text(src.replace(anchor,
                    f'for (size_t i={start}; i<trial.size(); ++i) trial[i] *= 2.f;'))
    subprocess.run(['g++', '-std=c++17', '-O2', '-ffp-contract=off', '-pthread', '-I.',
                    '-Isrc', '-D_USE_MATH_DEFINES', path, 'test/rx/stream_vs_whole.cpp',
                    '-o', tmp/'shifted'], cwd=root, check=True)


def run(tmp, bundle):
    shifted(tmp)
    for seed in (8030101, 8920101, 8930101):
        truth = Random(seed).randbytes(240)
        (tmp/'in').write_bytes(truth)
        subprocess.run([bundle/'tx', '--mode', '150S', '--lead', '0.5', '--tail', '1.0',
                        'in', 'tx.wav'], cwd=tmp, check=True, capture_output=True)
        stock, ref = receive(tmp, 'modem_rx', truth)
        for name in ('trial', 'shifted'):
            err, check = receive(tmp, name, truth)
            assert ref == check
            delta = [b-a for a,b in zip(stock, err, strict=True)]
            peak = delta.index(max(delta))+1
            print(seed, name, 'peak', peak, 'first changed',
                  next((j+1 for j,d in enumerate(delta) if d != 0), None),
                  'peak share', max(delta)/sum(delta), 'first eight', delta[:8], flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as folder:
        work = Path(folder)
        build(work, Path(sys.argv[1]).resolve())
        run(work, Path(sys.argv[2]).resolve())
