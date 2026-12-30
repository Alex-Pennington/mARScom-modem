# SPDX-License-Identifier: GPL-3.0-or-later
"""Disjoint diagnostic of post-acquisition rate substitution, paired by waveform."""
import os
from exposure604fe import image, MANIFEST, json, score, sha256, Path, sys
from clock604fi import e, patch, TemporaryDirectory, modify, EDIT


def select(root,seen):
    files=image(root,MANIFEST)
    for order,arch in enumerate(('arm64','x86_64'),1):
        rows=[r for i in range(648)
              for r in json.loads(files[f'39-{arch}/results/batch-{i:04d}.json'])[2]
              if (order==1 or r[0][0]>=4900016) and r[0][0] not in seen
              and r[0][1]==-5 and r[0][4]==.5 and len(r[1])>=100
              and r[2][0][:4]==[1,1,1,4*len(r[1])] and r[2][0][5]==0]
        def rank(r):
            t=r[0]
            return (t[5]!=6,t[2:4]!=[75,20],t[6]!=450,
                    sha256(f'604fj-{t[0]}'.encode()).digest())
        wrong=min((r for r in rows if score(r)=='WWW' and
                   r[1][90:100]!=r[2][0][-1][90:100]),key=rank)
        exact=min((r for r in rows if score(r)=='EEE'),key=lambda r:
                  (r[0][2:9]!=wrong[0][2:9],abs(len(r[1])-len(wrong[1])),rank(r)))
        yield order,wrong
        yield order,exact


# Generator order, seed, carrier and clock sign, second path level and passband.
PANEL=[(1,4805188,1,-6,300,2350), (1,4805350,1,-6,300,2350),
       (2,4905515,-1,0,300,2700), (2,4906171,-1,6,450,2550)]


def replay(d,t,order,clock=None):
    with patch.dict(os.environ,{}):
        for key in ('EARLY604FI','LATE604FI','FO604FI','PIVOT604FI'):
            os.environ.pop(key,None)
        if clock is not None:
            os.environ['EARLY604FI']=clock.hex()
        (ref,arms,wave),raw=e.run(d,d/'probe',t,order)
    assert raw[:len(wave)]==wave
    lines=raw[len(wave):].splitlines(keepends=True)
    plain=b''.join(s for s in lines if not s.startswith(b'Gate '))
    tr=e.parse(plain)
    q,b=tr[0]
    assert ''.join(w[4][-1] for w in b[:arms[0][4]])[:len(arms[0][-1])]==arms[0][-1]
    if clock is not None:
        assert q[3]==clock
    return (ref,wave,arms[1],tr[1]),arms[0],q,b


def classify(truth,arm):
    if not arm[2]:
        return 'M',None
    assert arm[:2]==[1,1] and arm[3]==4*len(arm[-1])
    if arm[3]!=len(truth)*4:
        return 'W',None
    errors=e.tr.errors(truth,arm)
    assert errors is not None
    return ('W' if sum(errors) else 'E'),[(j,n) for j,n in enumerate(errors) if n]


def check(d,case,record=None):
    order,seed,sign,level,lo,hi=case
    t=[seed,-5,75*sign,20*sign,.5,level,lo,hi,'dual']
    native,a,q,b=replay(d,t,order)
    truth=native[0]
    assert len(truth)>=100
    if record:
        args,ref,arms=record
        assert args[:9]==t and truth==ref and a==arms[0][:5]+arms[0][-1:]
    old=classify(truth,a)
    assert old[0]==('W' if seed in (4805188,4905515) else 'E')
    if old[0]=='W':
        assert 9 in dict(old[1])
    fixed,c,s,h=replay(d,t,order,1+t[3]*1e-6)
    assert fixed==native and q[:3]==s[:3] and q[5:]==s[5:] and abs(q[4]-s[4])<1e-9
    new=classify(truth,c)
    print(seed,round((q[3]-1)*1e6,4),t[3],a[2:5],old,c[2:5],new,
          'same bytes',a[-1]==c[-1],flush=True)
    for tag,x in [('native',b),('forced',h)]:
        if len(x)>9:
            print(tag,'word9',round(x[9][1],6),x[9][2],flush=True)
    return old[0]+new[0],a[-1]!=c[-1]


def report():
    records=[None]*4
    if len(sys.argv)>1:
        root,seen=map(Path,sys.argv[1:])
        chosen=list(select(root,set(map(int,seen.read_text().split()))))
        assert [(o,r[0][0]) for o,r in chosen]==[case[:2] for case in PANEL]
        records=[r for o,r in chosen]
    edit=EDIT.replace('long end=mask604==1','long end=mask604==0 ? 0 : mask604==1')
    with TemporaryDirectory() as tmp:
        d=Path(tmp)
        with patch.object(e.tr,'EDIT',edit):
            e.tr.build(d/'probe',modify=modify)
        print([check(d,case,r) for case,r in zip(PANEL,records)])


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report()
