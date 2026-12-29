"""Apply 1032 without labels to the two unshifted 968 cases."""
from hashlib import sha256
from pathlib import Path
from random import Random
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace

import numpy as np
from feedback1023 import trace
from float1019 import build
from fresh1003 import iq_bytes, receive, render
from locate1032 import metrics, scores
from quarter957 import packed, read, observe


def check(root,cache,dest,d,exe):
    assert sha256((root/'core.py').read_bytes()).hexdigest()==(
        '2354324ab8ecaeb9c663031332b39dc9a46ced3e185b98884c632ff48e6e4871')
    sys.path[:0] = [str(root),str(root/'third_party/m110-modem/test/harris')]
    import core
    import modem
    assert modem.RATE==96000 and modem.OFFSET==10000
    dest.mkdir(mode=0o700)
    for seed,pin in [(9680102,'c9588523ce4f45cb'),(9680101,'5f7ee5f548762ab9')]:
        key = f'{seed}-0'
        a = SimpleNamespace(seed=seed,sigma=30000,truth=Random(seed).randbytes(240))
        pcm = dict(core.signals(render(root,d,a.truth,()),a))['noise']
        assert core.sha(pcm).startswith(pin)
        _,f,out,log = receive(exe,d,iq_bytes(modem,d,pcm))
        truth,v = read(cache,key)
        assert a.truth==packed(truth) and f['success']==f['eom']=='1'
        assert out==packed(observe(v,1920)[0])
        lines = [l for l in log.splitlines() if l.startswith(
            ('F1023 ','Q1019 ','SYM1020 ','MAP1019 '))]
        raw = np.array([float.fromhex(l.split()[1]) for l in lines if l.startswith('Q1019 ')])
        mapping, = [[int(x) for x in l.split()[1:]] for l in lines if l.startswith('MAP1019 ')]
        q = np.pad(np.clip(raw,-127,127).astype(np.int8),(0,18720-len(raw)))
        repeats = q.reshape(-1,720)[:,mapping].tobytes()
        (dest/key).write_text('\n'.join(lines))
        (dest/(key+'.cache')).write_bytes((cache/key).read_bytes()+repeats)
        s = scores(*metrics(dest,dest,key,'.cache'))
        err = [j for j in range(1920) if (out[j//8]^a.truth[j//8])>>(j%8)&1]
        print(key,'stock',len(err),sorted({j//90 for j in err}),'scores',s[:,7],
              'max other',np.delete(s,7,axis=1).max(1),flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    root,cache,dest = [Path(p).resolve() for p in sys.argv[1:]]
    with TemporaryDirectory() as tmp:
        d = Path(tmp)
        check(root,cache,dest,d,build(root,d,trace))
