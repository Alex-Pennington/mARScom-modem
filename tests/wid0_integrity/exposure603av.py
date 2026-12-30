# SPDX-License-Identifier: GPL-3.0-or-later
"""Does a confident conditional marker expose earlier errors? No receiver edits."""
from prior603as import (prior,change,run,grade,extract,Path,sys,
                        TemporaryDirectory,build)
from scope603au import cases


def stock(s):
    s = change(prior(s),'if(trial603 && ip->input_bits==40){',
               'if(!use_predict && ip->input_bits==40){')
    s = change(s,'if(in.path_delay()!=0)std::abort();',r'''
            int native603=in.path_delay();
            std::fprintf(stderr,"Native %d\n",native603);
''')
    return change(s,'int use603=lag603;',
                  'int use603=native603?native603:lag603;')


def sample(row,d):
    arch,t,truth,(a,_),labels = row
    args = t[:-1]+['0']
    order = 1 if arch=='arm64' else 2
    with TemporaryDirectory() as tmp:
        wave = Path(tmp)/'wave'
        digest,before,_ = run(args,order,wave)
        sha,after,log = run(args,order,wave,True,exe=d/'probe')
    assert digest==sha and before==after and after[1]==truth
    assert after[2]==[a[:8]+a[-1:]] and a[2:4]==[0,-1]
    if labels[0]=='ineligible':
        assert not a[1] and a[4]==1 and len(a[-1])==192
        print(t[0],'ineligible, ID failed, no SHORT comparison',flush=True)
        return
    assert a[1] and a[4]*10>=len(truth)+8
    starts = [i for i,l in enumerate(log) if l.startswith('Prior ')]+[len(log)]
    native, = {int(l.split()[1]) for l in log if l.startswith('Native ')}
    last = len(truth)//10
    assert len(starts)>=last+2 and len(truth)%10==2
    for i in (last-1,last):
        lo,hi = starts[i:i+2]
        lag = native or int(log[lo].split()[1])
        if not lag:
            print(t[0],i,'abstain')
            continue
        measured,((v,base),) = extract(log[lo:hi],a[-1][10*i:10*i+10])
        assert measured==lag
        byte = all(x[0]==int(truth[10*i:10*i+2],16) for x in v)
        print(t[0],labels[0],i,native,lag,grade(v),byte,
              [round(x[2],9) for x in v],
              [round(x[1]-b,9) for x,b in zip(v,base)],flush=True)


def report(root,d):
    build(d,stock)
    targets = (4809470,4906352,4800183,4900993)
    selected = {row[1][0]:row for row in cases(root) if row[1][0] in targets}
    for seed in targets:
        sample(selected[seed],d)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(*map(Path,sys.argv[1:]))
