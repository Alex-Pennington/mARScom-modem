# SPDX-License-Identifier: GPL-3.0-or-later
"""Probe genuine and preceding words without relabeling the receiver."""
from damaged603ap import audit,build,run,pack,Path,sys,TemporaryDirectory,best
from restrict603af import image,MANIFEST,json,CELL,score,reduced


def observe(s):
    s = audit(s)
    i = s.index('    if(block!=std::atol(')
    j = s.index('    double f0=score(word)',i)
    return s[:i]+r'''
    std::fprintf(stderr,"Delay %d\n",delay);
'''+s[j:]


def eligible(root,cell=CELL):
    files = image(root,MANIFEST)
    for order,arch in enumerate(('arm64','x86_64'),1):
        for i in range(648):
            for row in json.loads(files[f'39-{arch}/results/batch-{i:04d}.json'])[2]:
                t,truth,pair = row
                if order==2 and t[0]<4900016:
                    continue
                if t[1:9]!=cell or any(a[5] for a in pair) or len(truth)%10!=2:
                    continue
                if score(row)=='EEE':
                    yield order,*reduced(row)


def extract(log,data):
    delays = [int(l.split()[1]) for l in log if l.startswith('Delay ')]
    obs = [l.split()[1:] for l in log if l.startswith('Observed ')]
    rows = [l.split()[1:] for l in log if l.startswith('Conditional ')]
    assert len(set(delays))==1 and len(delays)==len(obs)==len(data)//10
    assert len(rows)==len(obs)*256
    out = []
    for j,(_,w,f,p) in enumerate(obs):
        assert int(w)==pack(data,j)
        part = rows[j*256:(j+1)*256]
        for x,(idx,b,_,_) in enumerate(part):
            assert x==int(idx) and int(b)==pack(f'{x:02x}4b65a5b2',0)
        out.append(([best([float.fromhex(r[k]) for r in part]) for k in (2,3)],
                    [float.fromhex(f),float.fromhex(p)]))
    return delays[0],out


def grade(scores):
    f,p = scores
    agree = f[0]==p[0] and min(f[2],p[2])>0
    return agree,agree and f[2]>=.009376469 and p[2]>=.007440090


def pair(t,order,truth,d,original):
    args = t[:-1]+['2']
    with TemporaryDirectory() as tmp:
        _,before,_ = run(args,order,Path(tmp)/'original',exe=original)
        _,after,log = run(args,order,Path(tmp)/'audit',exe=d/'probe')
    assert before==after and truth==after[1]
    trial, = after[2]
    assert trial[2:4]==[1,len(truth)*4] and trial[-1]==truth
    assert len(truth)>=12 and truth[-10:-2]!='4b65a5b2'
    return extract(log,truth+'4b65a5b2')


def report(root,d,original):
    build(d,observe)
    counts = [0,0,0]
    for order,t,truth,arms in eligible(root):
        if counts[order]==2:
            continue
        delay,obs = pair(t,order,truth,d,original)
        if delay:
            print('skip',t[0],delay,flush=True)
            continue
        counts[order]+=1
        prev,last = obs[-2][0],obs[-1][0]
        correct = all(x[0]==int(truth[-2:],16) for x in last)
        for name,v in [('preceding',prev),('terminal',last)]:
            print(t[0],name,grade(v),[round(x[2],9) for x in v],flush=True)
        if not correct or not grade(last)[1] or grade(prev)[1]:
            print('reject',counts[1:],'byte correct',correct)
            return
    print('coverage',counts[1:])


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(*map(Path,sys.argv[1:]))
