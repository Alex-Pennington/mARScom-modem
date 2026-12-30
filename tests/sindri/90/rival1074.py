# SPDX-License-Identifier: GPL-3.0-or-later
"""Track identity, pairwise cost and coverage of the seven-error competitor."""
from cross1073 import Path,sys,Random,scale,pinned,symmetric,errors,donors,gaps
from cost1072 import packed,rolling,np
from support929 import observe


def report(folder):
    data = pinned(folder,'10500102-0')
    truth = Random(10500102).randbytes(240)
    seven = None
    previous = {}
    losses = []
    eight, = [packed(rolling(r)) for name,_,r in donors(scale(data,6)) if name=='01']
    assert errors(truth,eight)==8
    for n in range(2,7):
        inputs = scale(data,n)
        new = symmetric(*inputs)[1]
        if n==2:
            seven, = new-{truth}
            assert errors(truth,seven)==7
        assert new==({truth,seven} if n<6 else {truth})
        print(n,'identity',seven in new,'errors',sorted(errors(truth,w) for w in new))
        selected = {}
        support = []
        for name,c,rows in donors(inputs):
            word = packed(rolling(rows))
            a,b = gaps(truth,seven,rows)
            if word==seven:
                support.append(c)
                selected[name] = a+b
            if name in previous and word!=seven:
                losses.append((n,name,previous[name],a+b,errors(truth,word)))
                print('lost',name,previous[name],a+b,'winner errors',errors(truth,word))
            if name=='01':
                if n>=5:
                    v = np.clip(rows.sum(1),-127,127).tolist()
                    emitted,terminal,mask = observe(v,1920)
                    changed = [i for i,(x,y) in enumerate(zip(emitted,terminal,strict=True))
                               if x!=y]
                    assert packed(emitted)==word and packed(terminal)==seven
                    assert (changed,len(mask))==(([],0) if n==5 else ([637],10))
                delta = sum(gaps(seven,eight,rows))
                assert delta==658
                assert delta+a+b==sum(gaps(truth,eight,rows))
                print('01 eight minus seven',delta,'eight minus truth',delta+a+b)
            if (word not in (truth,seven) or (a+b<=0 and word!=seven)
                    or (a+b>=0 and word==seven)):
                print('check',name,a,b,a+b,errors(truth,word))
        missing = [j for j in range(4) if all(j in c for c in support)]
        assert (not missing)==(seven in new)
        print('support',selected,'missing',missing,flush=True)
        assert len(selected)==[6,6,5,5,3][n-2]
        assert missing==([] if n<6 else [3])
        previous = selected
    assert losses==[(4,'023',-4,30,0),(6,'01',-74,-60,8),(6,'013',-4,8,0)]


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
