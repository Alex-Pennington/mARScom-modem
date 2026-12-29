"""Two disjoint 150S timing triplets per condition with no output selection."""
from hashlib import sha256
from pathlib import Path
from random import Random
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace

from fourier944 import errors, iq_bytes, receive, render, shifts


def run(root, d):
    assert sha256((root/'core.py').read_bytes()).hexdigest() == (
        '2354324ab8ecaeb9c663031332b39dc9a46ced3e185b98884c632ff48e6e4871')
    sys.path[:0] = [str(root), str(root/'third_party/m110-modem/test/harris')]
    import core
    import modem
    assert modem.RATE == 96000 and modem.OFFSET == 10000
    for seed in (9450101, 9450102):
        a = SimpleNamespace(seed=seed, sigma=30000, truth=Random(seed).randbytes(240))
        for kind, pcm in core.signals(render(root, d, a.truth, ()), a):
            if kind == 'pure':
                continue
            sets = []
            for lag, signal, clips in [(0, pcm, 0), *shifts(pcm, (.25, -.25))]:
                _, f, raw, _ = receive(root/'rx', d, iq_bytes(modem, d, signal))
                bad = errors(a.truth, raw)
                print(seed, kind, lag, core.sha(signal)[:16], clips, f['success'],
                      f['eom'], f['start_s'], f['end_s'], len(bad), sorted(bad), flush=True)
                sets.append(bad)
            base, pos, neg = sets
            print('common bits 0+, 0-, +-, all', len(base & pos), len(base & neg),
                  len(pos & neg), len(base & pos & neg), flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(Path(sys.argv[1]).resolve(), Path(tmp))
