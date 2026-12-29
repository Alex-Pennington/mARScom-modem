"""Two independent seeds, with four correlated timing and tail conditions each."""
from hashlib import sha256
from pathlib import Path
from random import Random
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace

import numpy as np
from half1025 import build, decode, iq_bytes, render
from quarter957 import shifts


def gate(kind,old,new):
    if kind=='null':
        return 'empty' if old[0]==new[0]==() else 'stop'
    if old[0]!=new[0] or old[0][:3]!=('150S','1','1') or old[0][-1]!='240':
        return 'stop'
    if old[2]==new[2]=='E':
        return 'retain'
    if kind=='noise' and old[2]=='W':
        if new[2]=='E':
            return 'repair'
        if old[1]==new[1]:
            return 'unchanged wrong'
    return 'stop'


def check(root,d,trial):
    assert sha256((root/'core.py').read_bytes()).hexdigest()==(
        '2354324ab8ecaeb9c663031332b39dc9a46ced3e185b98884c632ff48e6e4871')
    sys.path[:0] = [str(root),str(root/'third_party/m110-modem/test/harris')]
    import core
    import modem
    assert modem.RATE==96000 and modem.OFFSET==10000
    gains = []
    for seed in (10280101,10280102):
        a = SimpleNamespace(seed=seed,sigma=30000,truth=Random(seed).randbytes(240))
        signals = dict(core.signals(render(root,d,a.truth,()),a))
        x = np.frombuffer(signals['noise'],dtype='<i2').astype(float)
        rms = np.sqrt(np.mean(x[254400:283200]**2))
        z = np.random.default_rng(seed+13000000).normal(0,rms,len(x))
        signals['null'] = np.rint(z).clip(-32768,32767).astype('<i2').tobytes()
        arms = [(kind,0,signals[kind],0) for kind in ('intact','pure','null')]
        arms.extend(('noise',*entry) for entry in shifts(signals['noise'],(.25,-.25)))
        results = []
        for kind,delay,raw,clips in arms:
            assert clips==0
            base = iq_bytes(modem,d,raw)
            for tail in ((0,3) if kind=='noise' else (3,)):
                iq = base+bytes(tail*96000*8)
                path = d/'paired.cf32'
                path.write_bytes(iq)
                old,new = [decode(rx,d,a.truth) for rx in (root/'rx',trial)]
                assert path.read_bytes()==iq
                result = gate(kind,old,new)
                print(seed,kind,delay,tail,sha256(iq).hexdigest()[:16],old[0],new[0],
                      old[3],new[3],result,flush=True)
                results.append(result)
                if result=='stop' or ('repair' in results and 'unchanged wrong' in results):
                    print('REJECT')
                    return
        assert len(results)==7
        if 'repair' in results:
            gains.append(seed)
    print('PASS' if gains else 'INCONCLUSIVE',gains)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    root = Path(sys.argv[1]).resolve()
    with TemporaryDirectory() as tmp:
        d = Path(tmp)
        check(root,d,build(root,d))
