# SPDX-License-Identifier: GPL-3.0-or-later
"""Measure preamble support for the timing vote on identical receiver audio."""
from unittest.mock import patch
import guard524
import fit524
from trace529 import root,source,np,os,run,json,TemporaryDirectory,Path


def check(seed):
    t,order,noise,digest,rows = json.loads((root/str(seed)/'receiver').read_text())
    stock = rows[0]
    os.environ.update(PAYLOAD524=str(seed),NOISE526=str(noise),SHIFT524='0')
    with TemporaryDirectory() as tmp:
        path = Path(tmp)/str(seed)
        for exe,read in [(source/'probe',False),(guard524.pre/'probe',True)]:
            sha,(_,_,[out]),_ = run(t,order,path,read,exe)
            assert digest==sha and out[:5]==stock[:5] and out[-1]==stock[-1]
        with patch.object(guard524,'pre',Path(tmp)),patch.object(fit524,'root',Path(tmp)):
            d,_,chips,y = fit524.read(seed)
            k,one,two = fit524.basis(chips,d)
            single = fit524.profile(y[:,k],one)[0][:,0].sum(1)
            dual = fit524.profile(y[:,k],two)[0].sum(2)
            j = dual.sum(0).argmin()
            gains = (single-dual[:,j])/(abs(y[:,k])**2).sum()
            print(seed,d,d+fit524.offset[j],np.round(gains*1000,4),guard524.allow(seed))


if __name__=='__main__':
    for seed in [5291602,5291603,5290102]:
        check(seed)
