# SPDX-License-Identifier: GPL-3.0-or-later
"""Isolate changes of the rescore mask with training and correlations held fixed."""
import train604fn as t
from unittest.mock import patch

GROUPS=r"""
            auto flip=[&](int symbol,int finger){
                auto a=s.fingers,b=used;
                int n=0;
                for(int i=0;i<nsym;++i){
                    for(int j=0;j<NF;++j){
                        if ((symbol>=0 && i!=symbol) || (finger>=0 && j!=finger)) continue;
                        if (a[i][j]==b[i][j]) continue;
                        a[i][j]=used[i][j];
                        b[i][j]=s.fingers[i][j];
                        ++n;
                    }
                }
                if(n || (symbol==-1 && finger==-1)){
                    const auto first=rescore(s.training,a,s.correlations);
                    const auto second=rescore(v,b,corr);
                    std::fprintf(stderr,"Flip %ld %d %d %d %d %010llx %010llx\n",
                                 index,symbol,finger<0 ? 99 : finger-R,n,
                                 (symbol<0 || finger<0) ? -1 : int(used[symbol][finger]),
                                 bits604(first),bits604(second));
                }
            };
            flip(-1,-1);
            if(changes){
                for(int i=0;i<nsym;++i){
                    flip(i,-1);
                    for(int j=0;j<NF;++j)
                        if(used[i][j]!=s.fingers[i][j]) flip(i,j);
                }
                for(int j=0;j<NF;++j) flip(-1,j);
            }
"""

PANEL={4805360:(9,[0,0,26]),4801671:(6,[8,None,None]),
       4805514:(None,[0,0,0]),4909892:(None,[0,0,0])}


def partition(n,xs,groups):
    positions={(i,o) for i,o in groups if i>=0 and o!=99}
    assert len(positions)==n
    assert set(groups)==positions|{(-1,99)}|{(i,99) for i,_ in positions}|{
        (-1,o) for _,o in positions}
    assert groups[-1,99]==(n,-1,xs[2],xs[5])
    for (i,o),(count,sign,x,y) in groups.items():
        subset=[p for p in positions if (i==-1 or p[0]==i) and (o==99 or p[1]==o)]
        assert len(subset)==count
        assert (sign in (0,1)) if (i,o) in positions else (sign==-1)
        if count==1:
            assert groups[subset[0]][2:]==(x,y)
        if count==n:
            assert (x,y)==(xs[2],xs[5])
        if count==0:
            assert (x,y)==(xs[0],xs[7])
    return positions


def observe(seed,ref,rows,lines):
    plain=[]
    groups={}
    for line in lines:
        if not line.startswith('Flip '):
            plain.append(line)
            continue
        _,j,i,o,n,s,x,y=line.split()
        g=groups.setdefault(int(j),{})
        key=(int(i),int(o))
        assert key not in g
        g[key]=(int(n),int(s),x,y)
    t.audit(seed,ref,rows,plain)
    arms,crosses,rates=t.parse(plain)
    assert set(crosses)==set(groups)
    focus=PANEL[seed][0]
    if focus is None:
        assert all(j in crosses for j in range(len(ref)//10))
    else:
        assert focus in crosses
    for j,(n,xs) in crosses.items():
        g=groups[j]
        positions=partition(n,xs,g)
        target=ref[10*j:10*j+10]
        if len(target)<10 or (focus is not None and focus!=j):
            continue
        print('word',seed,j,'positions',len(positions),'base',
              [t.distance(target,xs[k]) for k in (0,7)],flush=True)
        for (i,o),(count,sign,x,y) in sorted(g.items()):
            print('flip',i,o,count,sign,t.distance(target,x),t.distance(target,y),
                  int(x==xs[2]),int(y==xs[5]),flush=True)
    return rates


def report():
    shadow=t.SHADOW
    k=shadow.rindex('        }')
    with patch.object(t,'SHADOW',shadow[:k]+GROUPS+shadow[k:]), \
         patch.object(t,'EXPECTED',PANEL):
        old=t.a.run
        def observe_run(d,case,archive,original):
            assert original==t.audit
            return old(d,case,archive,observe)
        with patch.object(t.a,'run',observe_run):
            t.report()


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report()
