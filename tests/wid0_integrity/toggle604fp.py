# SPDX-License-Identifier: GPL-3.0-or-later
"""Study coverage and damage from single-symbol changes in stock rescoring."""
from collections import Counter
import train604fn as t
from train604fn import a


def choose(root,seen):
    archive,_=a.audit(root,seen)
    extra=[]
    for order in (1,2):
        for label in ('WWW','EEE'):
            group=[]
            for seed,r in archive.items():
                args,truth,arms=r
                if seed in seen or (1 if seed<4900016 else 2)!=order:
                    continue
                if args[1]!=-5 or len(truth)<40 or arms[0][:4]!=[1,1,1,4*len(truth)] or arms[0][5]:
                    continue
                if a.score(r)!=label or (label=='WWW' and truth[20:30]==arms[0][-1][20:30]):
                    continue
                group.append(args[:9])
            key=lambda u:a.sha256(f'604fp-{u[0]}'.encode()).digest()
            extra.append((order,min(group,key=key)))
    return archive,extra


FRESH=[(1,[4800329,-5,-75,-20,.5,-6,300,2350,'dual']),
       (1,[4806492,-5,75,20,.5,6,300,2700,'dual']),
       (2,[4909562,-5,75,20,.5,-6,300,2350,'dual']),
       (2,[4904729,-5,-75,-20,1,6,300,2700,'dual'])]
WORDS={4805682:2,4801671:6,4805360:9,4902120:2}
WRONG={4805682,4801671,4800329,4909562}
SHADOW=r"""
        if ((pos-in.start_sym)/(nsym*kWalshLen)-1==word604fp){
            /* LAMBDA */
            if(rescore(v,used,corr)!=initial604fa) throw std::runtime_error("self");
            for(int i=0;i<nsym;++i)
                for(int j=0;j<NF;++j) if(j!=R){
                    auto other=used;
                    other[i][j]=!other[i][j];
                    const auto result=rescore(v,other,corr);
                    std::fprintf(stderr,"Toggle %d %d %d %010llx\n",
                                 i,j-R,int(other[i][j]),bits604(result));
                }
        }
"""


def build(dest):
    kit=a.kit
    replace,copy=kit.replace,kit.shutil.copyfile
    code=t.SHADOW[t.SHADOW.index('auto rescore='):t.SHADOW.index('int changes=')]
    assert code.count('/* ORIGINAL */')==1
    def edit(f,k,v):
        if f.name=='appd_walsh.h':
            with a.patch.object(t,'SHADOW',SHADOW.replace('/* LAMBDA */',code)):
                t.instrument(f,replace)
        elif 'redraw(c.seed, 60410)' not in v:
            replace(f,k,v)
    def fixture(src,dst,*args,**kw):
        out=copy(src,dst,*args,**kw)
        if a.Path(src).name=='paired604ab.cpp':
            replace(dst,'inline bool flat604;', 'inline int word604fp;')
            replace(dst,'arm<2','arm<1')
            replace(dst,'flat604=arm==1;', 'word604fp=std::stoi(std::getenv("WORD604FP"));')
        return out
    with a.patch.object(kit,'replace',edit),a.patch.object(kit.shutil,'copyfile',fixture):
        kit.build(dest)


def counts(target,baseline,edits):
    domain={(i,o) for i in range(40) for o in range(-7,8) if o}
    assert len(edits)==len(domain) and {(i,o) for i,o,s,x in edits}==domain
    assert all(s in (0,1) and len(x)==10 for _,_,s,x in edits)
    return [Counter(t.distance(target,x) for _,_,s,x in edits if s==op)
            for op in (0,1)],sum(x!=baseline for _,_,_,x in edits)


def audit(seed,j,ref,row,trace):
    blocks=[]
    edits=[]
    for line in trace:
        tag,*v=line.split()
        if tag=='Block':
            blocks.append([float.fromhex(v[0]),int(v[1]),None,None])
        elif tag=='D':
            assert len(v)==3 and blocks[-1][2] is None
            blocks[-1][2]=v
        elif tag=='Gate':
            blocks[-1][3]=tuple(map(int,v))
        elif tag=='Toggle':
            assert len(blocks)==j+1
            edits.append((*map(int,v[:3]),v[3]))
        else:
            raise ValueError(line)
    assert row[:4]==[1,1,1,4*len(ref)]
    assert ''.join(b[2][-1] for b in blocks[:row[4]])[:len(ref)]==row[-1]
    target=ref[10*j:10*j+10]
    q,alt,(first,base,final),gate=blocks[j]
    assert len(target)==10 and final==row[-1][10*j:10*j+10]
    assert (target!=final)==(seed in WRONG)
    hist,changed=counts(target,base,edits)
    print(seed,j,round(q,7),alt,gate,'first,base,final',
          [t.distance(target,x) for x in (first,base,final)],
          'changed',changed,'remove/add',hist,flush=True)


def run(d,case,archive):
    import os
    order,args=case
    seed=args[0]
    j=WORDS.get(seed,2)
    proc=a.subprocess.run([d/'probe',*a.arguments((args,order)),d/'wave'],
                          capture_output=True,check=True,timeout=180,
                          env=dict(os.environ,WORD604FP=str(j)))
    ref,line=proc.stdout.decode().splitlines()
    f=line.split()
    assert f[0]=='0' and len(f)==10
    row=list(map(int,f[1:6]))+[f[9]]
    if archive:
        terms,truth,arms=archive[seed]
        assert terms[:9]==args and ref==truth and row==arms[0][:5]+arms[0][-1:]
    audit(seed,j,ref,row,proc.stderr.decode().splitlines())


def report():
    archive={}
    if len(a.sys.argv)>1:
        root,seen=map(a.Path,a.sys.argv[1:])
        archive,panel=choose(root,set(map(int,seen.read_text().split())))
        assert panel==FRESH
    cases=[case for case in a.KNOWN+a.FRESH if case[1][0] in WORDS]+FRESH
    assert len(cases)==len({u[0] for _,u in cases})==8
    with a.TemporaryDirectory() as tmp:
        d=a.Path(tmp)
        build(d/'probe')
        for case in cases:
            run(d,case,archive)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report()
