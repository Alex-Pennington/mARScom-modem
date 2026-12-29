"""Check the 1020 symbol projection against whole 150S payloads. No delivery."""
from hashlib import sha256
from pathlib import Path
from random import Random
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace

import numpy as np

from float1019 import build, encode
from fresh1003 import grade, iq_bytes, receive, records, render
from phase1020 import instrument, observe


def trace(h):
    instrument(h)
    f = h.with_name('soft_demapper.h')
    key = 'float llr = 2.0f * sym.real() / sigma2_;'
    assert f.read_text().count(key)==1
    f.write_text(f.read_text().replace(key,key+r'''
        std::fprintf(stderr,"VAR1021 %a\n",double(sigma2_));'''))


def compare(key,lines,truth,v,rows):
    var, = {float.fromhex(s.split()[1]) for s in lines if s.startswith('VAR1021 ')}
    raw = np.array([float.fromhex(s.split()[1]) for s in lines if s.startswith('Q1019 ')])
    mapping, = [[int(j) for j in s.split()[1:]] for s in lines if s.startswith('MAP1019 ')]
    assert sorted(mapping)==list(range(len(mapping))) and 0<=rows.size-len(raw)<len(mapping)
    frame,z,order,*_ = observe(key,lines,raw,mapping,rows.size,
                               np.array([1-2*b for b in encode(truth)]),v)

    def demap(values):
        llr = np.float32(2)*np.asarray(values.real,np.float32)/np.float32(var)*np.float32(12.7)
        x = np.pad(np.clip(llr,-127,127).astype(int),(0,rows.size-len(llr)))[order]
        return x,np.clip(x.sum(axis=1),-127,127)

    x,baseline = demap(z)
    assert np.array_equal(x,rows) and np.array_equal(baseline,v)
    _,group = np.unique(frame,return_inverse=True)
    squares = z**2
    pool = np.zeros(group.max()+1,complex)
    np.add.at(pool,group,squares)
    other = pool[group]-squares
    assert np.min(np.bincount(group))>2 and np.all(abs(other)>1e-12)
    for i in range(0,len(z),97):
        j = np.flatnonzero(group==group[i])
        np.testing.assert_allclose(other[i],sum(squares[j[j!=i]]),atol=1e-12)
    rotated = z*np.exp(-.5j*np.angle(other))
    _,trial = demap(rotated)
    a,b = (grade(truth,y[:,None],[1])[1:] for y in (baseline,trial))
    print(key,a,b,'changed sums',sum(baseline!=trial),flush=True)
    return np.array(b)-a


def main(root,d,cache):
    assert sha256((root/'core.py').read_bytes()).hexdigest() == (
        '2354324ab8ecaeb9c663031332b39dc9a46ced3e185b98884c632ff48e6e4871')
    sys.path[:0] = [str(root),str(root/'third_party/m110-modem/test/harris')]
    import core
    import modem
    exe = build(root,d,trace)
    changes = []
    for key,truth,v,rows in records(cache):
        seed,kind = key.split('-')
        args = SimpleNamespace(seed=int(seed),sigma=30000,truth=Random(int(seed)).randbytes(240))
        raw = next(raw for name,raw in core.signals(render(root,d,args.truth,()),args) if name==kind)
        iq = iq_bytes(modem,d,raw)
        stock,_,payload,_ = receive(root/'rx',d,iq)
        traced,_,other,log = receive(exe,d,iq)
        assert stock==traced and payload==other
        changes.append(compare(key,log.splitlines(),truth,v,rows))
    diff = np.array(changes)
    print('reject' if (diff>0).any() or (diff[1::2].sum(axis=0)>=0).any() else 'review')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as d:
        main(Path(sys.argv[1]).resolve(),Path(d),Path(sys.argv[2]))
