# SPDX-License-Identifier: GPL-3.0-or-later
"""Observe word 11 under fixed terminal noise. Keep traces outside the repository."""
from pathlib import Path
import sys

import numpy as np
from marker604n import EXPECTED, NOISE, MARK, bits, build, cases, change, image, MANIFEST, run, score

TRACE = r'''
            if(!use_predict && nsym==40){
                if(i==0){
                    std::fprintf(stderr,"State604 %a %a %a %a",tau,wr,h.real(),h.imag());
                    for(int o=0;o<NF;o++)
                        std::fprintf(stderr," %a %a %a",g[o].real(),g[o].imag(),pw[o]);
                    std::fprintf(stderr,"\n");
                }
                if(pos==in.start_sym+11*1280){
                    for(int k=0;k<32;k++){
                        auto z=in.sample(pos+i*32+k,0);
                        std::fprintf(stderr,"Grid604 %a %a\n",z.real(),z.imag());
                    }
                }
            }
'''
SOFT = r'''
        if(!use_predict && nsym==40 && pos==in.start_sym+12*1280){
            for(int k=0;k<80;k++)
                std::fprintf(stderr,"Soft604 %a %a\n",blk[k],rescored[k]);
        }
'''


def instrument(d):
    f = d/'m110d/appd_walsh.h'
    k = '            bool alt = i == nsym - 1;'
    s = change(f.read_text(),k,TRACE+k)
    k = '        // Deep fades can leave a valid Short block boundary'
    f.write_text(change(s,k,SOFT+k))


def target(root):
    (order,row), = [(o,r) for o,r in cases(image(root,MANIFEST),3,1,3) if r[0][0]==4804433]
    t = row[0].copy()
    t[1] = 8
    return order,t,row[1]


def parse(log,trial):
    words = [s.split() for s in log if s.startswith('W604 ')]
    a = trial[2][0]
    assert len(words)==a[4]==12 and not a[5]
    def stream(k):
        return ''.join(w[k][-6:]+w[k][:-6] for w in words)
    first,second = stream(4),stream(5)
    truth = bits(trial[1])
    assert len(truth)==432 and first[:432]==truth
    assert second.find(MARK)==a[3] and bool(a[2])==(a[3]>=0)
    assert bits(a[-1])[:432]==second[:432]
    assert [i for i,x in enumerate(truth) if x!=second[i]]==EXPECTED
    def errors(s):
        return [i for i,x in enumerate(MARK) if s[i+432]!=x]
    def table(key,shape):
        vals = np.array([[float.fromhex(v) for v in s.split()[1:]]
                         for s in log if s.startswith(key+' ')])
        assert vals.shape==shape and np.isfinite(vals).all(),(key,vals.shape)
        return vals
    print(score(trial),a[3],errors(first),errors(second),'bq',words[-1][2],flush=True)
    return dict(state=table('State604',(12,49)),grid=table('Grid604',(1280,2)),
                soft=table('Soft604',(80,2)))


def capture(root,d):
    order,t,truth = target(root)
    noise = change(NOISE,'i<end ? 2 : 4;', 'i<end ? 2 : i<end+5120 ? 4 : 8;')
    d.mkdir(mode=0o700)
    build(d/'src',noise,instrument)
    for mask in (3,7):
        wave = d/f'wave{mask}'
        digest,trial,log = run(t,order+10*mask,wave,exe=d/'src/probe')
        assert (digest,trial)==run(t,order,wave,True)[:2]
        assert trial[1]==truth and score(trial)=={3:'MMM',7:'WWW'}[mask]
        assert 'Window604 54911 60031' in log
        np.savez(d/f'{mask}.npz',**parse(log,trial))


def compare(d):
    x,y = [np.fromfile(d/f'wave{m}',dtype='f8') for m in (3,7)]
    diff = np.flatnonzero(x.view('u8')!=y.view('u8'))
    assert diff[0]==60031
    print('audio',len(x),diff[0],diff[-1]+1)
    for j in (0,32,64,128,256,512):
        v=(x-y)[65151+j:70271]
        print('offset',j,'peak',abs(v).max(),'rms',np.sqrt(np.mean(v*v)))
    with np.load(d/'3.npz') as a,np.load(d/'7.npz') as b:
        delta = abs(a['state']-b['state'])
        for name,idx in [('timing',0),('carrier',slice(1,4)),('fingers',slice(4,None))]:
            z = delta[:,idx].reshape(12,-1).max(1)
            print(name,np.flatnonzero(z),'word11 max',z[-1])
        for m in (a,b):
            print('word11',m['state'][-1,:4])
        grid = np.linalg.norm(a['grid']-b['grid'],axis=1)
        print('grid',np.count_nonzero(grid),grid.max(),grid[128:].max(),grid[-1])
        print('sign differences',np.sum(np.sign(a['soft'])!=np.sign(b['soft']),axis=0))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    root,d = map(Path,sys.argv[1:3])
    if sys.argv[3:]!=['cached']:
        capture(root,d)
    compare(d)
