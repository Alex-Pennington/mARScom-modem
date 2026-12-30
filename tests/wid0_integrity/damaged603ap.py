# SPDX-License-Identifier: GPL-3.0-or-later
"""Early marker diagnostic on archived damaged full words only."""
import os
from unittest.mock import patch
from interior603ao import inspect,change,build,run,pack,Path,sys,TemporaryDirectory,best
from restrict603af import panel,controls


def audit(s):
    k = '    double f0=score(word), p0=predict(word,0);'
    s = inspect(s)
    i = s.index('inline void probe603ao(')
    j = s.index('template<class Trainer>',i)
    helper = s[i:j]
    # At zero delay the two template columns coincide. Fit one column
    # in the observer only. Never alter walsh_recover or the returned word.
    h = '            if (det <= 0) continue;'
    helper = change(helper,h,r"""
            if(delay==0){
                if(aa<=0)std::abort();
                for(int j=0;j<alignments;++j)explained[j]+=std::norm(ay[j])/aa;
                continue;
            }
"""+h)
    h = '            if(det<=1e-12)continue;'
    helper = change(helper,h,r"""
            if(delay==0){
                if(aa<=1e-12)std::abort();
                for(int k=std::max(lo,0);k<std::min(hi,count);++k)
                    err+=std::norm(y[k]-ay0/aa*a[k]);
                continue;
            }
"""+h)
    return change(s[:i]+helper+s[j:],k,r'''
    if(block!=std::atol(std::getenv("AUDIT_POS")))return;
    auto ref=std::strtoull(std::getenv("AUDIT_WORD"),nullptr,10);
    double ft=score(ref),pt=predict(ref,0);
    std::fprintf(stderr,"Reference %d %a %a\n",delay,ft,pt);
'''+k)


def report(root,d,original):
    build(d,audit)
    samples = {t[0]:(order,t,truth,p) for order,t,truth,p in panel(root)}
    samples.update({t[0]:(o,t,r,p) for o,(t,r,p) in controls(root) if t[0]==4802289})
    count = 0
    for seed in (4806902,4802289,4803161,4805429,4809155,4901541,4902513,4902675,4909479):
        order,t,truth,pair = samples[seed]
        args = t[:-1]+['2']
        with TemporaryDirectory() as tmp:
            _,before,_ = run(args,order,Path(tmp)/'control',exe=original)
            trial, = before[2]
            assert before[1]==truth and trial[2:4]==[1,len(truth)*4]
            for i in range(len(truth)//10):
                word = pack(truth,i)
                if all(pack(a[-1],i)==word for a in pair):
                    continue
                assert truth[10*i+2:10*i+10]!='4b65a5b2'
                # Read the position from the unchanged trace, no fixed preamble offset.
                with patch.dict(os.environ,AUDIT_POS='-1',AUDIT_WORD='0'):
                    _,check,log = run(args,order,Path(tmp)/'position',exe=d/'probe')
                assert check==before
                pos = [l.split()[2] for l in log if l.startswith('Stage 2 ')][i]
                with patch.dict(os.environ,AUDIT_POS=pos,AUDIT_WORD=str(word)):
                    _,after,log = run(args,order,Path(tmp)/'score',exe=d/'probe')
                assert after==before
                obs, = [l.split()[1:] for l in log if l.startswith('Observed ')]
                ref, = [l.split()[1:] for l in log if l.startswith('Reference ')]
                assert obs[0]==pos and int(obs[1])==pack(trial[-1],i)
                rows = [l.split()[1:] for l in log if l.startswith('Conditional ')]
                assert len(rows)==256
                f,p = [best([float.fromhex(r[j]) for r in rows]) for j in (2,3)]
                agree = f[0]==p[0] and min(f[2],p[2])>0
                strong = agree and f[2]>=.009376469 and p[2]>=.007440090
                def gaps(x):
                    return [round(v[1]-float.fromhex(y),8) for v,y in zip((f,p),x,strict=True)]
                print(seed,i,int(ref[0]),(word^int(obs[1])).bit_count(),agree,strong,gaps(obs[2:]),gaps(ref[1:]),flush=True)
                count += 1
                if strong:
                    print('reject')
                    return
    assert count==11


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(*map(Path,sys.argv[1:]))
