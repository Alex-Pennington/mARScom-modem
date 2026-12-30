# SPDX-License-Identifier: GPL-3.0-or-later
"""Select a shadow lag on the immediately preceding decoded word."""
from lag603ar import (observe,eligible,grade,extract,build,run,Path,sys,
                      TemporaryDirectory,panel,change,LAGS)
from truth603q import pack


def prior(s):
    s = observe(s)
    i = s.index('inline void probe603ao')
    j = s.index('    auto predict=',i)
    helper = s[i:j]+'    return score(word);\n}\n'
    helper = change(helper,'inline void probe603ao','inline double preceding603')
    helper = change(helper,'std::abs(delay)','10')
    s = s[:i]+helper+s[i:]
    k = '    int recovery_delay = 0;'
    s = change(s,k,'    int lag603=0;\n'+k)
    return change(s,'            probe603ao(in,pos-nsym*kWalshLen,recovery_timing,in.path_delay(),',r'''
            if(in.path_delay()!=0)std::abort();
            std::fprintf(stderr,"Prior %d",lag603);
            double top603=-1;
            int next603=0;
            for(int lag:{-10,-9,9,10}){
                double q=preceding603(in,pos-nsym*kWalshLen,recovery_timing,
                                      lag,code,ip->increment,w);
                std::fprintf(stderr," %a",q);
                if(q>top603){top603=q;next603=lag;}
                else if(q==top603)next603=0;
            }
            std::fputc('\n',stderr);
            int use603=lag603;
            lag603=next603;
            if(use603)probe603ao(in,pos-nsym*kWalshLen,recovery_timing,use603,
''')


def audit(t,order,truth,d,original):
    args = t[:-1]+['2']
    with TemporaryDirectory() as tmp:
        digest,before,_ = run(args,order,Path(tmp)/'wave',exe=original)
        sha,after,log = run(args,order,Path(tmp)/'wave',True,exe=d/'probe')
    assert digest==sha and before==after and truth==after[1]
    trial, = after[2]
    assert trial[2:4]==[1,len(truth)*4]
    data = trial[-1]+'4b65a5b2'
    starts = [i for i,l in enumerate(log) if l.startswith('Prior ')]+[len(log)]
    assert (len(starts)-1)*10>=len(data)
    use = 0
    result = {}
    for i,(start,end) in enumerate(zip(starts,starts[1:])):
        _,lag,*scores = log[start].split()
        assert int(lag)==use
        if use and (i+1)*10<=len(data):
            measured,((v,base),) = extract(log[start:end],data[i*10:(i+1)*10])
            assert measured==use
            result[i] = measured,v,base
        q = list(map(float.fromhex,scores))
        use = LAGS[1+q.index(max(q))] if q.count(max(q))==1 else 0
    return result


def cases(root):
    a, = [r for r in eligible(root) if r[1][0]==4902351]
    yield a,[9,10]
    for r in panel(root):
        order,t,truth,pair = r
        if t[0] in (4803161,4805429,4809155,4901541,4902513,4902675,4909479):
            yield r,[i for i in range(len(truth)//10)
                     if pack(truth,i)!=pack(pair[0][-1],i)]


def report(root,d,original):
    build(d,prior)
    n = 0
    for (order,t,truth,_),indices in cases(root):
        rows = audit(t,order,truth,d,original)
        for i in indices:
            n += 1
            if i not in rows:
                print(t[0],i,'abstain',flush=True)
                continue
            lag,v,base = rows[i]
            correct = all(x[0]==int(truth[i*10:i*10+2],16) for x in v)
            print(t[0],i,lag,grade(v),correct,[round(x[2],9) for x in v],
                  [round(x[1]-b,9) for x,b in zip(v,base)],flush=True)
    assert n==10


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(*map(Path,sys.argv[1:]))
