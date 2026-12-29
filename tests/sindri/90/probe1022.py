"""Compare the 150S data projections with both bracketing probe segments."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np
from float1019 import build, encode
from fresh1003 import iq_bytes, receive, records, render
from phase1020 import instrument, observe
from random import Random
from types import SimpleNamespace
from hashlib import sha256


def trace(h):
    instrument(h)
    key = '            // Skip probe symbols but advance scrambler'
    s = h.read_text()
    i = s.index(key,s.index('SYM1020'))
    h.write_text(s[:i]+r'''
            auto copy1022 = scrambler;
            for(int j=0;j<known_len;++j) {
                auto v = all_symbols[idx+unknown_len+j]*phase_rot;
                std::fprintf(stderr,"P1022 %zu %d %d %a %a\n",size_t(idx/pattern_len),
                        j,int(copy1022.next()),double(v.real()),double(v.imag()));
            }
''' + s[i:])


def analyze(key,lines,truth,v,rows):
    raw = np.array([float.fromhex(s.split()[1]) for s in lines if s.startswith('Q1019 ')])
    mapping, = [[int(j) for j in s.split()[1:]] for s in lines if s.startswith('MAP1019 ')]
    assert sorted(mapping)==list(range(720)) and 0<=rows.size-len(raw)<720
    frame,z,order,signs,*_ = observe(key,lines,raw,mapping,rows.size,
                                   np.array([1-2*b for b in encode(truth)]),v)
    assert np.array_equal(np.pad(np.clip(raw,-127,127).astype(int),(0,rows.size-len(raw)))[order],rows)
    known = {}
    for line in lines:
        if not line.startswith('P1022 '):
            continue
        _,f,j,s,r,i = line.split()
        f,j,s = map(int,(f,j,s))
        # Last two patterns of a 36-pattern short block use Walsh 7 then 4.
        d = {34:7,35:4}.get(f%36,0)
        polarity = (-1)**((d & (j%8)).bit_count()) if j<16 else 1
        assert j==len(known.setdefault(f,[]))
        known[f].append(complex(float.fromhex(r),float.fromhex(i))*np.exp(-1j*s*np.pi/4)*polarity)
    assert set(known)==set(frame) and all(len(y)==20 for y in known.values())
    a = np.array([1416,1417])
    target = order[a].ravel()
    f = frame[target]
    assert f.tolist()==[286,287,258,259,269,276,277,277]
    x = z[target]*signs[a].repeat(4)
    before,after = (np.array([np.mean(known[j+k]) for j in f]) for k in (-1,0))
    assert min(abs(np.r_[before,after]))>0
    y = np.stack([x.real,(x*np.conj(before)/abs(before)).real,(x*np.conj(after)/abs(after)).real])
    print(key,'max abs probe degrees',np.degrees(abs(np.angle(np.r_[before,after]))).max(),
          'negative counts',(y<0).sum(1),'fixed by both',sum((y[0]<0)&(y[1]>0)&(y[2]>0)),
          'site sums',y.reshape(3,2,4).sum(2).round(5),flush=True)
    if key.endswith('-intact'):
        assert (y>0).all() and (np.r_[before,after].real>0).all()


def main(root,d,cache,trace=trace,analyze=analyze):
    assert sha256((root/'core.py').read_bytes()).hexdigest()==(
        '2354324ab8ecaeb9c663031332b39dc9a46ced3e185b98884c632ff48e6e4871')
    sys.path[:0]=[str(root),str(root/'third_party/m110-modem/test/harris')]
    import core
    import modem
    exe = build(root,d,trace)
    for key,truth,v,rows in records(cache):
        seed,kind = key.split('-')
        args = SimpleNamespace(seed=int(seed),sigma=30000,truth=Random(int(seed)).randbytes(240))
        raw = next(raw for name,raw in core.signals(render(root,d,args.truth,()),args) if name==kind)
        iq = iq_bytes(modem,d,raw)
        stock,_,payload,_ = receive(root/'rx',d,iq)
        traced,_,other,log = receive(exe,d,iq)
        assert stock==traced and payload==other
        analyze(key,log.splitlines(),truth,v,rows)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as d:
        main(Path(sys.argv[1]).resolve(),Path(d),Path(sys.argv[2]))
