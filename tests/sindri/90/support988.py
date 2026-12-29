"""Deduplicate 987 rivals before contrasting native and waveform costs."""
from hashlib import sha256
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from bounds987 import encode, enumeration, metric, read
from fixed983 import cost, fit, impair, wave
from neighbor982 import build, signal, verify

PINS = {9680101: ('5f7ee5f548762ab9','4a586aad5f2415e0','b9d5ff01d4f15b3e'),
        9680102: ('c9588523ce4f45cb','2202c40e34b2bd8a','61ba3e9361e5c9f8')}


def flip(word, positions):
    result = word.copy()
    for k in positions:
        result[k] ^= 1
    return result


def supports(folder):
    code, _ = enumeration()
    losses = {}
    for i,j,expected in ((0,668,54),(1,636,202),(1,665,36),(1,668,36)):
        truth,v = read(folder,f'9680101-{i}')
        start = j-6
        w = [2*x*(1-2*b) for x,b in zip(v[:3840],encode(truth),strict=True)]
        costs = code @ w[2*start:2*start+40]
        assert costs.min() == -expected
        for mask in (costs == costs.min()).nonzero()[0]:
            positions = tuple(start+k for k in range(14) if (mask>>k)&1)
            rival = flip(truth, positions)
            assert metric(truth,v[:3840])-metric(rival,v[:3840]) == expected
            losses.setdefault(positions,[]).append((i,j))
    return losses


def records(root, d, folder):
    assert sha256((root/'core.py').read_bytes()).hexdigest() == (
        '2354324ab8ecaeb9c663031332b39dc9a46ced3e185b98884c632ff48e6e4871')
    sys.path.insert(0, str(root))
    import core
    exe = build(root,d)
    for seed,pins in PINS.items():
        for i,pin in enumerate(pins):
            key = f'{seed}-{i}'
            truth,v = read(folder,key)
            (early,_), = verify(exe,truth,[v],seed==9680102)
            y, delay, ppm, digest = signal(core,root,d,key,truth)
            assert pin == digest
            timing = fit(y,wave(root,d,early))
            yield key,truth,v,early,y,timing


def run(root, d, folder):
    losses = supports(folder)
    print(losses)
    for key,truth,v,early,y,timing in records(root,d,folder):
        def residual(word):
            template = impair(wave(root,d,word),*timing)
            return cost(y[32:-32],template[32:-32],len(y))
        base = residual(truth)
        for label,positions in enumerate(losses):
            rival = flip(truth,positions)
            print(key,label,metric(rival,v[:3840])-metric(truth,v[:3840]),
                  round(residual(rival)-base),flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(Path(sys.argv[1]).resolve(),Path(tmp),Path(sys.argv[2]))
