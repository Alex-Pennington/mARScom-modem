# SPDX-License-Identifier: GPL-3.0-or-later
"""Fixed rivals at three locked timings. Test whether replacing the
native pulse by the preamble-selected filter improves truth margins
on every fresh draw without sacrificing known beneficial recovery.
Eight disjoint stream-1 draws per block, no regenerated candidate lists.
"""
from copy import copy
from tempfile import TemporaryDirectory
from unittest.mock import patch
from noise537 import DEST,Path,os,run,json
from lock538 import generate,sample,recover,correlate
from rival541 import receiver,root,reference,shifted,np,fit,matrix
from consensus540 import grid
from capture530 import capture,setup

CASES = [(5411503,5,5412001),(4806902,2,5412021),(5410501,4,5412041),(5411501,8,5412061)]


def draws(s,i,z,first,f):
    p = root/str(s)
    t,order,seed,sha,[stock] = json.loads((p/'receiver').read_text())
    assert t[6:9]==[450,2550,'dual']
    with TemporaryDirectory(dir=DEST) as tmp:
        directory = Path(tmp)
        path = directory/str(s)
        path.mkdir()
        with patch.dict(os.environ,PAYLOAD524=str(s),NOISE526=str(seed),SHIFT524='0',
                        TRACE529=str(path/'part'),PART537='0'):
            digest,(_,_,[result]),_ = run(t,order,path/'audio',False,DEST/'probe')
        assert digest==sha and result==stock
        clean = grid(s,i,directory,'part').y
    noise = z.y-clean
    _,unit = generate([seed,*range(first,first+8)])
    u = np.zeros(2*noise.shape[1]-1)
    u[::2] = abs(noise[1])**2-np.mean(abs(noise[1])**2)
    k = correlate(abs(unit[0])**2,u,mode='valid').argmax()
    pos,freq = recover(unit[0],noise[1],k)
    assert abs(freq-f)<1e-7
    coords = pos+np.arange(-1,2)[:,None]+2*np.arange(noise.shape[1])
    values = np.stack([sample(x,f,coords) for x in unit])
    values *= np.vdot(values[0],noise).real/np.vdot(values[0],values[0]).real
    np.testing.assert_allclose(values[0],noise,rtol=0,atol=1e-8)
    return np.concatenate([z.y[None],clean[None]+values[1:]])


def test(s,i,first):
    z,base,band,d,f = receiver(s,i)
    truth = reference(s,i)
    rival = base[1] if s==4806902 else base[-1]
    assert truth!=rival and band==(450,2550)
    y = draws(s,i,z,first,f)
    def gaps(model):
        x = copy(model)
        templates = [matrix(x,w) for w in (truth,rival)]
        margins = []
        for observed in y:
            x.y = observed
            scores = [fit(x,a).max() for a in templates]
            margins.append(1000*(scores[0]-scores[1]))
        return np.array(margins)
    a = gaps(z)
    b = gaps(shifted(z,band,f,z.lag,0))
    print(s,'original',np.round([a[0],b[0]],4),'fresh wins',int(sum(a[1:]>0)),int(sum(b[1:]>0)),
          'fresh median',np.round([np.median(a[1:]),np.median(b[1:])],3),
          'min/max delta',np.round([(b-a)[1:].min(),(b-a)[1:].max()],3),
          'improved',int(sum(b[1:]>a[1:])),flush=True)


if __name__=='__main__':
    capture(*setup(4806902),4806902,4806902,'5fd58910a490ec98')
    for case in CASES:
        test(*case)
