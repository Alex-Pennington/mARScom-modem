# SPDX-License-Identifier: GPL-3.0-or-later
"""Counterfactual first-pass energy removals at fixed words on unmodified signals."""
from rates604fj import PANEL, Path, sys, image, json, MANIFEST, classify
from paths604fi import e, patch, TemporaryDirectory, EDIT, PAYLOAD, parse
from split604fc import masks
from stop604fb import damage

CASES=[(1,4805682,1,6,300,2700),(2,4902120,1,6,450,2550)]+PANEL

FILTER=r"""
                    if(family604>0 && family604<=3 && pos==in.start_sym+2560 && i==0){
                        if((family604&1) && o==R-3) continue;
                        if((family604&2) && o==R-1) continue;
                    }
                    if(family604==4 && pos==in.start_sym+1280*std::atoi(std::getenv("WORD604FK"))
                       && !used[i][o]) continue;
"""


def modify(f,replace):
    loop=e.LOOP.replace('flat604 || !std::getenv("DONOR604FC") ? -1 : 7','flat604 ? -1 : 4')
    loop=loop.replace('if(family604==-1)',PAYLOAD+'if(family604==-1)')
    with patch.object(e,'LOOP',loop),patch.object(e,'SET',''):
        e.modify(f,replace)
    key='                    mw[d] += std::norm(A[(size_t)o * 4 + d]);'
    replace(f,key,FILTER+key)


def selections(rows,j):
    s=rows[j][0]+rows[j+1][0][:1]
    assert len(s)==41
    return [masks(x,y) for x,y in zip(s,s[1:])]


def archive(root):
    files=image(root,MANIFEST)
    by_id={}
    for order,arch in enumerate(('arm64','x86_64'),1):
        seeds={t[1] for t in CASES if t[0]==order}
        for i in range(648):
            for r in json.loads(files[f'39-{arch}/results/batch-{i:04d}.json'])[2]:
                seed=r[0][0]
                if seed in seeds:
                    assert seed not in by_id
                    by_id[seed]=r
    assert set(by_id)=={x[1] for x in CASES}
    return by_id


def check(d,case,refcase=None):
    order,seed,sign,level,lo,hi=case
    t=[seed,-5,75*sign,20*sign,.5,level,lo,hi,'dual']
    j=2 if case in CASES[:2] else 9
    with patch.dict(e.os.environ,{'WORD604FK':str(j)}):
        (ref,arms,wave),raw=e.run(d,d/'probe',t,order)
    assert raw[:len(wave)]==wave
    if refcase:
        args,truth,archive_arms=refcase
        assert t==args[:9] and ref==truth
        assert arms[0]==archive_arms[0][:5]+archive_arms[0][-1:]
    trials,flat,out=parse(raw[len(wave):])
    assert set(trials)==set(range(-1,5)) and trials[-1]==trials[0]
    assert out[-1]==arms[0][-1] and arms[0][:4]==[1,1,1,len(ref)*4]
    (lock,own),end=trials[-1]
    first=selections(own,2)[0][1]
    choices=selections(own,j)
    extra=[(i,o) for i,(a,b) in enumerate(choices) for o in sorted(b-a)]
    print(seed,'word2 symbol0',sorted(first),'word',j,'active',
          sum(len(b) for a,b in choices),'new',extra,flush=True)
    for k in range(5):
        (q,b),stop=trials[k]
        word=2 if k<4 else j
        active=bool(first & {x for bit,x in ((1,-3),(2,-1)) if k&bit}) if k<4 else bool(extra)
        assert lock==q and own[:word]==b[:word] and own[word][:4]==b[word][:4]
        if not active:
            assert trials[k]==trials[-1] and out[k]==out[-1]
        if stop==end:
            assert b[word+1:]==own[word+1:]
            assert out[k][:10*word]==out[-1][:10*word] and out[k][10*word+10:]==out[-1][10*word+10:]
        result=classify(ref,[1,1,*stop,out[k]])
        print(k,active,result,'delta',e.distance(own[word][4],b[word][4]),
              'errors',damage(ref,word,b[word][4])[0],flush=True)


def report():
    records=archive(Path(sys.argv[1])) if len(sys.argv)>1 else {}
    edit=EDIT.replace('long end=mask604==1','long end=mask604==0 ? 0 : mask604==1')
    with TemporaryDirectory() as tmp:
        d=Path(tmp)
        with patch.object(e.tr,'EDIT',edit):
            e.tr.build(d/'probe',modify=modify)
        for case in CASES:
            check(d,case,records.get(case[1]))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report()
