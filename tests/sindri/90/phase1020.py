"""Playback BPSK pre-scale evidence on a single fixed rejoining competitor."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np
from float1019 import closest, encode, test


def instrument(h):
    key = 'soft_bit_t sb = demapper_bpsk.demap(descrambled_sym);'
    assert h.read_text().count(key)==1
    h.write_text(h.read_text().replace(key,key+r'''
                        std::fprintf(stderr,"SYM1020 %a %d %zu %d %a %a\n",
                            double(opts.snr_db),int(phase_offset),size_t(idx/pattern_len),i,
                            double(descrambled_sym.real()),double(descrambled_sym.imag()));'''))


def observe(seed,lines,raw,mapping,size,signs,v):
    rows = [l.split()[1:] for l in lines if l.startswith('SYM1020 ')]
    assert len(rows)==len(raw)
    (snr,offset), = {(float.fromhex(r[0]),int(r[1])) for r in rows}
    frame = np.array([int(r[2]) for r in rows])
    slot = np.array([int(r[3]) for r in rows])
    assert len(set(zip(frame,slot)))==len(rows)
    z = np.array([complex(float.fromhex(r[4]),float.fromhex(r[5])) for r in rows])
    scale = 25.4*(10**(snr/10)+1e-10)
    np.testing.assert_allclose(z.real*scale,raw,rtol=5e-7,atol=1e-6)
    order = np.arange(size).reshape(-1,len(mapping))[:,mapping]
    order = order.reshape(-1,4,2).transpose(0,2,1).reshape(-1,4)
    return frame,z,order,signs,scale,snr,offset,v


def evaluate(record,idx):
    frame,z,order,signs,scale,snr,offset,_ = record
    target = order[idx].ravel()
    assert len(set(target))==72 and max(target)<len(z)
    sign = signs[idx].repeat(4)
    x = z[target]*sign
    print('SNR',snr,'offset',offset,'scale',scale,'patterns',len(set(frame[target])),
          'real margin',2*x.real.sum(),'negative',sum(x.real<0))
    for site in (1416,1417):
        j = order[site]
        print(site,'patterns',frame[j],'real',np.round(z[j].real*signs[site],5))
    held = np.ones(len(z),bool)
    held[target] = False
    for label in ('native','exclude72','leave-one-out'):
        angles = []
        for i in target:
            train = frame==frame[i]
            if label=='exclude72':
                train &= held
            else:
                train[i] = False
            assert train.sum()>=2 and not train[i]
            angles.append(0 if label=='native' else .5*np.angle(np.sum(z[train]**2)))
        y = x*np.exp(-1j*np.array(angles))
        clipped = np.clip((y.real*scale).reshape(-1,4),-127,127).astype(int)
        print(label,'scaled',2*y.real.sum()*scale,'integer',2*np.clip(clipped.sum(1),-127,127).sum(),
              'negative',sum(y.real<0))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    records = {}

    def collect(seed,*args):
        records[seed] = observe(seed,*args)

    with TemporaryDirectory() as d:
        test(Path(sys.argv[1]).resolve(),Path(d),Path(sys.argv[2]),instrument,collect)
    _,_,_,signs,_,_,_,v = records[10030102]
    cost,bits = closest((2*v[:3840]*signs)[:,None],678,720,[1])
    idx = np.flatnonzero(list(encode([int(i in bits) for i in range(1920)])))
    assert cost==-12 and len(idx)==18 and {1416,1417}<=set(idx)
    for seed in (10030102,10030101):
        print(seed)
        evaluate(records[seed],idx)
