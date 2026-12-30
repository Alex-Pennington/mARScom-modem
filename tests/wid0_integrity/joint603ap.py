# SPDX-License-Identifier: GPL-3.0-or-later
"""Do the two positive maxima on 4809155 hide a common false improvement?"""
from damaged603ap import (Path,sys,TemporaryDirectory,os,patch,pack,run,panel)


def check(root,exe):
    (order,t,truth,pair), = [row for row in panel(root) if row[1][0]==4809155]
    with TemporaryDirectory() as tmp:
        def sample(pos):
            with patch.dict(os.environ,AUDIT_POS=str(pos),AUDIT_WORD=str(pack(truth,2))):
                _,(_,ref,(trial,)),log = run(t[:-1]+['2'],order,Path(tmp)/'wave',exe=exe)
            assert truth==ref and trial[-1]==pair[0][-1] and trial[2:4]==[1,248]
            return log
        pos = [l.split()[2] for l in sample(-1) if l.startswith('Stage 2 ')][2]
        log = sample(pos)
    _,_,w,f0,p0 = next(l.split() for l in log if l.startswith('Observed '))
    assert int(w)==pack(trial_data := pair[0][-1],2) and len(trial_data)==62
    gaps = [(float.fromhex(f)-float.fromhex(f0),float.fromhex(p)-float.fromhex(p0))
            for _,_,_,f,p in (l.split() for l in log if l.startswith('Conditional '))]
    assert len(gaps)==256
    print('positive fit, prediction, both',sum(f>0 for f,p in gaps),
          sum(p>0 for f,p in gaps),sum(min(x)>0 for x in gaps))
    print('largest minimum',round(max(map(min,gaps)),9))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    check(*map(Path,sys.argv[1:]))
