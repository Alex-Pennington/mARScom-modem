# SPDX-License-Identifier: GPL-3.0-or-later
"""Check how concentrated a prediction preference is without changing the fits."""
from held604aj import Path,sys,patch,fit,kit,observer,decision,pack,fit_audit
from math import isclose


def instrument(f):
    observer(f)
    k = '            for(int k=std::max(lo,0);k<std::min(hi,count);k++)'
    kit.replace(f,k,'            double before=err;\n'+k)
    k = '        double err=0;'
    kit.replace(f,k,k+' double quarter[4]{};')
    k = '        return 1-err/(energy[timing_radius]+1e-12);'
    kit.replace(f,'        }\n'+k,r'''
            quarter[i/10]+=(err-before)/(energy[timing_radius]+1e-12);
        }
        std::fprintf(stderr,"Parts %d %ld %llu %a %a %a %a\n",int(flat604),block,
            (unsigned long long)word,quarter[0],quarter[1],quarter[2],quarter[3]);
'''+k)


def contrast(base,other,gap):
    parts = [x-y for x,y in zip(base,other,strict=True)]
    assert len(parts)==4 and isclose(sum(parts),gap,abs_tol=1e-12,rel_tol=0)
    return parts,[gap-x for x in parts]


def audit(log,i,j,arm,truth):
    fit_audit(log,i,j,arm,truth)
    p = [x.split()[2] for x in log if x.startswith(f'Index {i} ')][j]
    def lines(name):
        return [x.split()[3:] for x in log if x.startswith(f'{name} {i} {p} ')]
    raw, = lines('Trial')
    old = float.fromhex(raw[1]),int(raw[0])
    base = float.fromhex(lines('BaseCV')[0][0])
    scores,cv = [{int(w):float.fromhex(v) for w,v in lines(tag)} for tag in ('Fit','CV')]
    rival,margin,_ = decision(old,base,scores,cv)
    parts = {}
    assert len(lines('Parts'))==1537
    for w,*v in lines('Parts'):
        key = int(w)
        row = list(map(float.fromhex,v))
        assert parts.setdefault(key,row)==row
        val = base if key==old[1] else cv[key]
        assert isclose(1-sum(row),val,abs_tol=1e-12,rel_tol=0)
    for name,key in [('rival',rival[1]),('truth',pack(truth,j))]:
        diff,rest = contrast(parts[old[1]],parts[key],cv[key]-base)
        print(i,j,name,*[[round(x,9) for x in group] for group in (diff,rest)],flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with patch.object(fit,'observe',instrument),patch.object(fit,'audit',audit):
        fit.report(Path(sys.argv[1]).resolve())
