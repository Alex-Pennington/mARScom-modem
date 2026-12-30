# SPDX-License-Identifier: GPL-3.0-or-later
"""Identify score blockers across frames and the whole gain interval."""
from bounds604fx import Q,Constraint,limits,describe
from missing604fz import fy,f,u,rivals
from frames604fy import np,terms


def interval(seed,target,pool,parts):
    a,b=map(Q,parts[target])
    rules=[Constraint(a-Q(parts[x][0]),b-Q(parts[x][1]),True,(seed,x)) for x in pool]
    bounds=limits(rules)
    for s in (Q(1,2),Q(1)):
        tests=[float(s)*(v-float(s)*p) for v,p in [parts[target]]+[parts[x] for x in pool]]
        assert all(rule.passes(s) for rule in rules)==all(t<tests[0] for t in tests[1:])
    blocking={rule.source[1] for rule in rules if rule.fit<=0 and rule.fit-rule.penalty<=0}
    if blocking:
        assert bounds is None
    return rules,bounds,blocking


def winner(pool,parts,s):
    if not pool:
        return None
    values={x:parts[x][0]-s*parts[x][1] for x in pool}
    best=max(values.values())
    word,=[x for x in pool if values[x]==best]
    return word


def split(delta,used):
    assert delta.shape==(2,40,15)
    by_finger=delta.sum(axis=1)
    by_group=delta.reshape(2,4,10,15).sum(axis=(2,3))
    by_fold=delta.reshape(2,10,4,15).sum(axis=(1,3))
    for pieces in (by_group,by_fold,by_finger):
        np.testing.assert_allclose(pieces.sum(axis=1),delta.sum(axis=(1,2)),atol=1e-8,rtol=0)
    for j in np.flatnonzero(used.sum(axis=0)):
        print('finger',j-7,int(used[:,j].sum()),by_finger[:,j].tolist())
    for name,pieces in [('group',by_group),('fold',by_fold)]:
        full=pieces[0]-pieces[1]
        print(name,'full',full.tolist(),'others',(full.sum()-full).tolist())
    return by_group,by_fold


def study(replay=fy.report):
    joint={'native':[],'flat':[]}
    patterns={}
    def check(seed,record):
        target,options,shared,corr,used,raw=record
        pools=rivals(target,options)
        pool=pools['union']
        compare=seed in (4801966,4808152,4904735)
        labels=set(pool)|{target}
        if compare:
            labels.update(pools['training'])
        leaders=[]
        for name,obs in [('native',corr),('flat',raw)]:
            parts={x:tuple(map(float,terms(x,obs,used).sum(axis=(1,2)))) for x in labels}
            rules,segment,blockers=interval(seed,target,pool,parts)
            joint[name].extend(rules)
            print(seed,name,'strict',describe(segment),'blockers',len(blockers))
            if not compare:
                assert segment==(Q(0),False,Q(1),True)
                continue
            if seed==4801966:
                assert len(blockers)=={'native':18,'flat':21}[name]
            else:
                limit={4808152:(0.8215654072,0.5667072413),
                       4904735:(0.6763854975,0.7378962640)}[seed][name=='flat']
                lo,left,hi,right=segment
                assert lo==0 and not left and not right and abs(float(hi)-limit)<1e-9
                assert any(r.fit-hi*r.penalty==0 for r in rules)
            for s in (1.,0.5):
                w=winner(pool,parts,s)
                leaders.append(w)
                train=winner(pools['training'],parts,s)
                assert (w==train)==(seed==4801966)
                assert f.fr.t.distance(target,w)==(19 if seed==4904735 else 17)
                print('rival',name,s,f.fr.t.distance(target,w),
                      'also training leader',w==train,'unavoidable',w in blockers)
            if seed==4801966:
                x=leaders[-2]
                delta=terms(target,obs,used)-terms(x,obs,used)
                fit,pen=delta.sum(axis=(1,2))
                print('fit penalty full half',fit,pen,fit-pen,0.5*fit-0.25*pen)
                assert (x in blockers)==(fit<=0 and fit-pen<=0)
                group,fold=split(delta,used)
                for part,indices in [(group,[1]),(fold,[])]:
                    full=part[0]-part[1]
                    assert np.flatnonzero(full.sum()-full>0).tolist()==indices
        if compare:
            assert len(set(leaders))==1
            print('distinct winners',seed,len(set(leaders)))
            patterns[seed]={int(x,16)^int(target,16) for x in leaders}
    replay(check)
    assert len(patterns)==3
    assert not patterns[4801966]&patterns[4808152]
    print('same error on two 17-bit cases',bool(patterns[4801966]&patterns[4808152]))
    for name,rules in joint.items():
        assert len(rules)==561 and limits(rules) is None
        print('joint',name,describe(limits(rules)),len(rules))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    study()
