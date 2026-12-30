# SPDX-License-Identifier: GPL-3.0-or-later
"""Count shared damage beyond complete pre-marker words and challenge flags."""
from ending603ay import (Counter,Path,sys,run,TemporaryDirectory,pack,flags,
                         inspect_word,image,MANIFEST,json,score)


def classify(r):
    t,truth,(a,p) = r
    if (len(truth)%10==2 or a[-1]!=p[-1] or
            any(x[1:4]!=[1,1,len(truth)*4] for x in (a,p))):
        return None
    assert t[8]=='dual' and len(a[-1])==len(truth)
    k = len(truth)//10*10
    return (a[-1][:k]!=truth[:k],a[-1][k:]!=truth[k:])


def select(files,order,arch,extra=False):
    start = 4800000 if order==1 else 4900016
    classes = Counter()
    exact = {}
    wrong = []
    for i in range(648):
        for r in json.loads(files[f'39-{arch}/results/batch-{i:04d}.json'])[2]:
            if r[0][0]<start:
                continue
            label = classify(r)
            if label is None:
                continue
            classes[label]+=1
            key = tuple(r[0][1:9]),len(r[1])
            if any(label):
                wrong.append((label,key,r))
            else:
                exact.setdefault(key,r)
    print(arch,classes,flush=True)
    if extra:
        for label,(cell,n),r in wrong:
            if label!=(False,True) or r[0][0]==4904523:
                continue
            controls = [v for (c,m),v in exact.items() if c==cell and (n-m)%10==0]
            yield r
            yield min(controls,key=lambda x:(abs(n-len(x[1])),x[0][0]))
        return
    seen = set()
    for label,key,r in wrong:
        if label not in seen and key in exact:
            seen.add(label)
            yield r
            yield exact[key]


def audit(order,r,observer):
    t,truth,(_,p) = r
    with TemporaryDirectory() as tmp:
        _,(_,ref,(arm,)),log = run(t[:-1]+['1'],order,Path(tmp)/'wave',exe=observer)
    assert ref==truth and arm==p[:8]+p[-1:]
    rows = [list(map(int,l.split()[-5:])) for l in log if l.startswith('Stage 1 ')]
    end = arm[3]
    old = inspect_word(rows,end)
    extended = flags(rows[:(end+39)//40])
    assert old.items()<=extended.items()
    payload = arm[-1]+'4b65a5b2'
    for j,row in enumerate(rows):
        if 10*(j+1)<=len(payload):
            assert pack(payload,j)==row[-1]
    errors = [sum((int(x,16)^int(y,16)).bit_count()
                  for x,y in zip(truth[j:j+10],arm[-1][j:j+10],strict=True))
              for j in range(0,len(truth),10)]
    print(t[0],score(r),end,old,extended,errors,flush=True)


def report(root,observer):
    files = image(root,MANIFEST)
    for order,arch in enumerate(('arm64','x86_64'),1):
        for r in select(files,order,arch):
            audit(order,r,observer)
    control, = [r for i in range(648,699)
                for r in json.loads(files[f'39-arm64/results/batch-{i:04d}.json'])[2]
                if r[0][0]==4810983]
    assert control[0][8]=='single' and score(control)=='MEM'
    audit(1,control,observer)
    extension(files,observer)


def extension(files,observer):
    for order,arch in enumerate(('arm64','x86_64'),1):
        for r in select(files,order,arch,True):
            audit(order,r,observer)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(*map(Path,sys.argv[1:]))
