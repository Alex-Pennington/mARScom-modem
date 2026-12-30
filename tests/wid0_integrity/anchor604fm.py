# SPDX-License-Identifier: GPL-3.0-or-later
"""Frozen WID 0 SHORT post-acquisition clock contrasts, synthetic local screen."""
import subprocess
from rates604fj import Path, sys, image, MANIFEST, json, score, sha256, TemporaryDirectory, patch
from native604fk import CASES
from archive604de import arguments
import kit604ab as kit


def audit(root,seen):
    files=image(root,MANIFEST)
    saved={}
    panel=[]
    for order,arch in enumerate(('arm64','x86_64'),1):
        rows=[r for i in range(648)
              for r in json.loads(files[f'39-{arch}/results/batch-{i:04d}.json'])[2]
              if order==1 or r[0][0]>=4900016]
        for row in rows:
            seed=row[0][0]
            assert seed not in saved
            saved[seed]=row
        for label in ('WWW','EEE'):
            choices=[r for r in rows if r[0][0] not in seen and r[0][1]==-5
                     and len(r[1])>=40 and r[2][0][:4]==[1,1,1,len(r[1])*4]
                     and score(r)==label]
            selected=min(choices,key=lambda r:sha256(f'604fm-{r[0][0]}'.encode()).digest())
            panel.append((order,selected[0][:9]))
    assert len(saved)==20720
    return saved,panel


KNOWN=[(o,[seed,-5,75*sg,20*sg,.5,level,lo,hi,'dual'])
       for o,seed,sg,level,lo,hi in CASES+[(1,4805360,1,6,450,2550)]]
FRESH=[(1,[4801671,-5,-75,-20,2,6,450,2550,'dual']),
       (1,[4805514,-5,75,20,.5,0,300,2700,'dual']),
       (2,[4907314,-5,75,20,1,0,300,2700,'dual']),
       (2,[4909892,-5,75,20,.5,0,300,2350,'dual'])]
NULL=[(o,[37126400+o,-5,sg*75,sg*20,.5,6,450,2550,'null'])
      for o,sg in [(1,1),(2,-1)]]
ANCHOR=r"""
        if (r.wid.waveform==0 && r.wid.interleaver==1 && r.wid.checksum_ok){
            const double before=spos(data_start_sym_);
            const double measured=rate_;
            if (arm604fm) {
                rate_=1.+(measured-1.)*(arm604fm==1 ? 0.5 : 0.);
                t0f_+=before-spos(data_start_sym_);
            }
            if(std::abs(before-spos(data_start_sym_))>1e-9)
                throw std::runtime_error("payload timing moved");
            std::fprintf(stderr,"Rate %d %a %a %a\n",arm604fm,measured,rate_,before);
        }
"""


def build(dest, observe=None):
    replace=kit.replace
    copy=kit.shutil.copyfile

    def edit(f,k,v):
        if f.name=='appd_walsh.h':
            rx=f.with_name('appd_rx.h')
            key='        r.data_start_sample = spos((double)data_start_sym_);'
            replace(rx,key,ANCHOR+key)
            if observe:
                observe(f,replace)
        elif 'redraw(c.seed, 60410)' not in v:
            replace(f,k,v)

    def fixture(src,dst,*args,**kw):
        out=copy(src,dst,*args,**kw)
        if Path(src).name=='paired604ab.cpp':
            replace(dst,'inline bool flat604;','inline int arm604fm;')
            replace(dst,'arm<2','arm<3')
            replace(dst,'flat604=arm==1;','arm604fm=arm;')
        return out

    with patch.object(kit,'replace',edit),patch.object(kit.shutil,'copyfile',fixture):
        kit.build(dest)


def outcome(ref,row):
    if not row[2]:
        return 'M'
    return 'E' if row[:4]==[1,1,1,len(ref)*4] and row[-1]==ref else 'W'


def evaluate(ref,base,test,noise=False):
    before,after=outcome(ref,base),outcome(ref,test)
    flags=[]
    if before=='E' and after!='E':
        flags.append('loss')
    if after=='W':
        if before!='W':
            flags.append('new wrong')
        elif base!=test:
            flags.append('changed wrong')
    if before==after=='M' and base!=test:
        flags.append('changed fragment')
    if noise and (after!='M' or before!='M'):
        flags.append('false completion')
    return int(not noise and before!='E' and after=='E'),flags


def run(d,case,archive,observe=None):
    order,t=case
    seed=t[0]
    p=subprocess.run([d/'probe',*arguments((t,order)),d/'wave'],capture_output=True,
                     check=True,timeout=180)
    ref,*lines=p.stdout.decode().splitlines()
    rows=[]
    for k,line in enumerate(lines):
        f=line.split()
        assert int(f[0])==k and len(f) in (9,10)
        rows.append(list(map(int,f[1:6]))+[f[9] if len(f)==10 else ''])
    assert len(rows)==3
    noise=t[-1]=='null'
    if archive and not noise:
        args,truth,arms=archive[seed]
        assert args[:9]==t and truth==ref and rows[0]==arms[0][:5]+arms[0][-1:]
    rates=[]
    trace=p.stderr.decode().splitlines()
    if observe:
        trace=observe(seed,ref,rows,trace)
    for line in trace:
        tag,k,*v=line.split()
        assert tag=='Rate' and int(k)==len(rates)
        nominal,actual,start=map(float.fromhex,v)
        assert actual==1+(nominal-1)*(1,.5,0)[int(k)]
        rates.append((nominal,start))
    if not noise:
        assert len(rates)==3 and len(set(rates))==1
    def summary(row):
        x=row[-1]
        return (outcome(ref,row),row[3],len(x)*4,
                (int(x,16)^int(ref,16)).bit_count() if len(x)==len(ref) else None)
    scores=[evaluate(ref,rows[0],r,noise) for r in rows[1:]]
    print(seed,round((rates[0][0]-1)*1e6,4) if rates else None,
          [summary(r) for r in rows],scores,flush=True)
    return scores


def report():
    archive={}
    if len(sys.argv)>1:
        root,seen=map(Path,sys.argv[1:])
        archive,panel=audit(root,set(map(int,seen.read_text().split())))
        assert panel==FRESH
    panel=KNOWN+FRESH+NULL
    assert len({t[0] for o,t in panel})==13
    with TemporaryDirectory() as tmp:
        d=Path(tmp)
        build(d/'probe')
        pairs=[run(d,case,archive) for case in panel]
        for name,results in zip(('half','zero'),zip(*pairs)):
            gains=sum(n for n,_ in results)
            flags=[f for _,fs in results for f in fs]
            print(name,gains,flags,'PASS' if gains and not flags else 'REJECT')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report()
