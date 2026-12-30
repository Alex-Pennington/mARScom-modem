# SPDX-License-Identifier: GPL-3.0-or-later
"""Compare two fixed proposals by prediction. Rank truth only after selection."""
import math
from unittest.mock import patch
import fit604ai as fit
from override_trace import held
from fit604ai import Path,sys,kit,pack


def observer(f):
    fit_observer(f)
    k = '    auto trial=best;'
    kit.replace(f,k,held.split('    bool triple=')[0]+r'''
    std::fprintf(stderr,"BaseCV %d %ld %a\n",int(flat604),block,predict(best.second));
'''+k)
    k = '        double q=score(w);'
    kit.replace(f,k,k+r'''
        std::fprintf(stderr,"CV %d %ld %llu %a\n",int(flat604),block,
                     (unsigned long long)w,predict(w));
''')


fit_observer = fit.observe
fit_audit = fit.audit


def decision(old,old_cv,scores,cv):
    assert scores.keys()==cv.keys() and all(math.isfinite(x) for x in
        [old[0],old_cv,*scores.values(),*cv.values()])
    if old[1] in cv:
        assert old_cv==cv[old[1]]
    rival = max((q,w) for w,q in scores.items())
    margin = cv[rival[1]]-old_cv
    return rival,margin,rival[1] if rival>old and margin>0 else old[1]


def audit(log,i,j,arm,truth):
    fit_audit(log,i,j,arm,truth)
    p = [x.split()[2] for x in log if x.startswith(f'Index {i} ')][j]
    def lines(name):
        return [x.split()[3:] for x in log if x.startswith(f'{name} {i} {p} ')]
    raw, = lines('Trial')
    old = float.fromhex(raw[1]),int(raw[0])
    base = float.fromhex(lines('BaseCV')[0][0])
    scores,cv = [{int(w):float.fromhex(v) for w,v in lines(tag)} for tag in ('Fit','CV')]
    assert len(scores)==len(lines('CV'))==1536
    rival,margin,take = decision(old,base,scores,cv)
    order = sorted(cv,key=lambda w:(cv[w],w),reverse=True)
    ref = pack(truth,j)
    print('prediction',i,j,'fit gap',round(rival[0]-old[0],9),
          'cv gap',round(margin,9),'truth gap',round(cv[ref]-base,9),
          'rank',order.index(ref)+1,'errors native, rival, gated, prediction',
          [(ref^x).bit_count() for x in (old[1],rival[1],take,order[0])],flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with patch.object(fit,'observe',observer),patch.object(fit,'audit',audit):
        fit.report(Path(sys.argv[1]).resolve())
