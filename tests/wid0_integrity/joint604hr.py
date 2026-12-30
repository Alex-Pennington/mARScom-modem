# SPDX-License-Identifier: GPL-3.0-or-later
"""Check blind word agreement and account for unchanged bits at a fixed endpoint."""
from pathlib import Path
from draw604hr import a,draw
from frames604fy import f,h,dual
from veto604hq import check,scores,distance

PANEL=[(1,[4805684,-5,75,20,.5,6,450,2550,'dual']),
       (1,[4804745,-5,-75,-20,2,0,300,2350,'dual']),
       (1,[4801625,-5,-75,-20,.5,-6,300,2350,'dual']),
       (2,[4908586,-5,75,20,.5,-6,300,2700,'dual']),
       (2,[4903594,-5,75,20,1,6,300,2700,'dual']),
       (2,[4905346,-5,75,20,.5,-6,300,2700,'dual'])]


def account(ref,stock,proposal):
    if len(ref)!=len(stock) or len(ref)<40 or (proposal is not None and len(proposal)!=10):
        raise ValueError('expected same fixed endpoint and one complete 40-bit word')
    revised=stock if proposal is None else stock[:20]+proposal+stock[30:]
    old=distance(ref,stock)
    new=distance(ref,revised)
    before=distance(ref[20:30],stock[20:30])
    after=distance(ref[20:30],revised[20:30])
    assert old-before==new-after>=0
    return before,after,old,new


def evaluate(seed,item):
    (t,opts,c,z,used,raw),ref,stock=item
    assert t==ref[20:30] and len(opts)==1536
    g,p,j,gap=check(list(zip(scores(c,z,used),scores(c,raw,used))))
    status=''.join('A' if w is None else 'E' if w==t else 'W' for w in (g,p,j))
    print(seed,'shared',len(c),'correct votes',c[t],'scores',status,
          'errors',[None if w is None else distance(t,w) for w in (g,p,j)],
          'phase lead',gap,'word and message errors',account(ref,stock,j),flush=True)


def replay(callback):
    archive={}
    if len(a.sys.argv)>1:
        root,seen=map(Path,a.sys.argv[1:])
        excluded=set(map(int,seen.read_text().split()))
        archive,_=a.audit(root,excluded)
        assert draw(archive,excluded)==PANEL
    patch=a.patch.object
    def extract(seed,j,ref,row,trace):
        assert j==2 and row[:4]==[1,1,1,4*len(ref)]
        # The outer audit checks the full message, the inner one checks word 2.
        with patch(f,'WRONG',{v[0] for _,v in PANEL[::3]}):
            return dual(seed,j,ref,row,trace),ref,row[-1]
    raw=h.OBS.replace('C603','Flat').replace('=corr[i]','=raw604fr[i]')
    wrong={v[0] for i,(_,v) in enumerate(PANEL) if i%3!=2}
    with patch(h,'OBS',h.OBS+raw),patch(f,'extract',extract),patch(f,'WRONG',wrong):
        f.run(archive,PANEL,callback)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    replay(evaluate)
