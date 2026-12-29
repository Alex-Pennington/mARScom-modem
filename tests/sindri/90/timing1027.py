"""Stress the unchanged Playback trial against the cached 968 baseline."""
from hashlib import sha256
from pathlib import Path
from random import Random
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace

from half1025 import build, decode, iq_bytes, render
from quarter957 import observe, packed, read, shifts

CASES = {
    9680102: [('c9588523ce4f45cb',0),('2202c40e34b2bd8a',0),('61ba3e9361e5c9f8',0)],
    9680101: [('5f7ee5f548762ab9',29),('4a586aad5f2415e0',30),('b9d5ff01d4f15b3e',8)]}


def check(root,d,trial,cache):
    assert sha256((root/'core.py').read_bytes()).hexdigest()==(
        '2354324ab8ecaeb9c663031332b39dc9a46ced3e185b98884c632ff48e6e4871')
    sys.path[:0] = [str(root),str(root/'third_party/m110-modem/test/harris')]
    import core
    import modem
    assert modem.RATE==96000 and modem.OFFSET==10000
    for seed,pins in CASES.items():
        a = SimpleNamespace(seed=seed,sigma=30000,truth=Random(seed).randbytes(240))
        pcm = dict(core.signals(render(root,d,a.truth,()),a))['noise']
        for i,(delay,raw,clips) in enumerate([(0,pcm,0),*shifts(pcm,(.25,-.25))]):
            prefix,expected = pins[i]
            assert not clips and core.sha(raw).startswith(prefix)
            truth,v = read(cache,f'{seed}-{i}')
            assert packed(truth)==a.truth
            old = packed(observe(v,1920)[0])
            assert len(old)==240 and sum((u^v).bit_count() for u,v in zip(old,a.truth))==expected
            (d/'paired.cf32').write_bytes(iq_bytes(modem,d,raw))
            fields,new,label,bad = decode(trial,d,a.truth)
            print(seed,delay,fields,expected,bad,old==new,flush=True)
            # 968 saved soft inputs and success/EOM, not timestamp metadata.
            if fields!=('150S','1','1','0.505','16.505','240') or (label!='E' and old!=new):
                print('STOP',seed,i)
                return


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    root,cache = [Path(p).resolve() for p in sys.argv[1:]]
    with TemporaryDirectory() as tmp:
        d = Path(tmp)
        check(root,d,build(root,d),cache)
