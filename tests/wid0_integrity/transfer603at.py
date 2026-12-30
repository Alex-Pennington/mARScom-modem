# SPDX-License-Identifier: GPL-3.0-or-later
"""Paired endpoint challenge in a disjoint channel cell."""
from prior603as import (prior,eligible,change,run,grade,extract,Path,sys,
                        TemporaryDirectory,build)

CELL = [-3,75,20,1,0,300,2350,'dual']


def filter_delay(s):
    k = '        if(trial603 && ip->input_bits==40){\n            uint64_t w=0;'
    return change(prior(s),k,r'''
        if(trial603 && ip->input_bits==40)
            std::fprintf(stderr,"Native %d\n",in.path_delay());
        if(trial603 && ip->input_bits==40 && !in.path_delay()){
            uint64_t w=0;''')


def sample(order,t,truth,d,original):
    args = t[:-1]+['2']
    with TemporaryDirectory() as tmp:
        wave = Path(tmp)/'wave'
        digest,after,log = run(args,order,wave,exe=d/'probe')
        lag, = {int(l.split()[1]) for l in log if l.startswith('Native ')}
        if lag:
            print('skip',t[0],lag,flush=True)
            return None
        sha,before,_ = run(args,order,wave,True,exe=original)
    assert digest==sha and before==after and truth==after[1]
    trial, = after[2]
    assert trial[2:4]==[1,len(truth)*4] and truth==trial[-1]
    assert len(truth)>=12 and truth[-10:-2]!='4b65a5b2'
    data = truth+'4b65a5b2'
    starts = [i for i,l in enumerate(log) if l.startswith('Prior ')]+[len(log)]
    assert len(starts)-1==len(data)//10
    last = len(starts)-2
    passes = []
    for i in (last-1,last):
        a,b = starts[i:i+2]
        lag = int(log[a].split()[1])
        ok = False
        if lag:
            measured,((v,_),) = extract(log[a:b],data[i*10:(i+1)*10])
            assert measured==lag
            hit = all(x[0]==int(truth[-2:],16) for x in v)
            ok = grade(v)[1] and hit if i==last else not grade(v)[1]
            print(t[0],i,lag,grade(v),[round(x[2],9) for x in v],
                  'correct' if i==last and hit else '-',flush=True)
        else:
            print(t[0],i,'abstain',flush=True)
            ok = i!=last
        passes.append(ok)
    return all(passes)


def report(root,d,original):
    build(d,filter_delay)
    tried,used = [0,0],[0,0]
    for order,t,truth,_ in eligible(root,CELL):
        j = order-1
        if tried[j]>=8 or used[j]>=2:
            continue
        tried[j]+=1
        outcome = sample(order,t,truth,d,original)
        if outcome is None:
            continue
        used[j]+=1
        if not outcome:
            print('reject',tried,used)
            return
    print('coverage',tried,used)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(*map(Path,sys.argv[1:]))
