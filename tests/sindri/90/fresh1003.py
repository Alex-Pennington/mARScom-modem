"""Disjoint 150S challenge of the frozen 1002 terminal weights. No delivery."""
from hashlib import sha256
from pathlib import Path
from random import Random
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace

import numpy as np

from quarter957 import iq_bytes, observe, packed, receive, render
from repeat990 import observer, unpack
from thirds999 import design, grade

WEIGHTS = [233,0,209,0,62,71,34,21,75,60,75,120,80]


def capture(root, d, cache):
    assert sha256((root/'core.py').read_bytes()).hexdigest() == (
        '2354324ab8ecaeb9c663031332b39dc9a46ced3e185b98884c632ff48e6e4871')
    sys.path[:0] = [str(root), str(root/'third_party/m110-modem/test/harris')]
    import core
    import modem
    assert modem.RATE == 96000 and modem.OFFSET == 10000
    exe = observer(root,d)
    for seed in (10030101,10030102):
        args = SimpleNamespace(seed=seed,sigma=30000,truth=Random(seed).randbytes(240))
        for kind,raw in core.signals(render(root,d,args.truth,()),args):
            if kind not in ('intact','noise'):
                continue
            key = f'{seed}-{kind}'
            iq = iq_bytes(modem,d,raw)
            stock, f, payload, _ = receive(root/'rx',d,iq)
            traced, _, other, log = receive(exe,d,iq)
            assert stock == traced and payload == other
            assert f['success'] == f['eom'] == '1'
            def values(prefix):
                x = [int(b) for s in log.splitlines() if s.startswith(prefix)
                     for b in s.split()[1:]]
                assert min(x) >= -128 and max(x) <= 127
                return np.array(x,dtype=np.int8)
            v, repeats = values('C990 '), values('R990 ')
            assert len(v) == 4680 and packed(observe(v.tolist(),1920)[0]) == payload
            unpack(repeats.tobytes(),v)
            with (cache/key).open('xb') as fp:
                fp.write(args.truth+v.tobytes()+repeats.tobytes())
            print(key,core.sha(raw)[:16],'verified',flush=True)


def records(cache):
    for seed in (10030101,10030102):
        for kind in ('intact','noise'):
            key = f'{seed}-{kind}'
            buf = (cache/key).read_bytes()
            assert buf[:240] == Random(seed).randbytes(240)
            truth = [(b >> k)&1 for b in buf[:240] for k in range(8)]
            v = np.frombuffer(buf[240:4920],dtype=np.int8).astype(np.int64)
            yield key,truth,v,unpack(buf[4920:],v)


def run(cache):
    for key,truth,v,rows in records(cache):
        x = design(rows,(630,634,692,720))
        print(key,grade(truth,v[:,None],[1]),grade(truth,x,[1]*13),
              grade(truth,x,WEIGHTS),flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    root, cache = map(lambda x: Path(x).resolve(),sys.argv[1:3])
    if sys.argv[3:] == ['capture']:
        with TemporaryDirectory() as tmp:
            capture(root,Path(tmp),cache)
    run(cache)
