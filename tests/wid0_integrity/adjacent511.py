# SPDX-License-Identifier: GPL-3.0-or-later
"""After agree510.build(). Three paired arms, frozen stock delivery.
Extend only from original conflicting anchors, never from extra probes.
Reject new wrongs, exact losses, increased errors and null accepts.
Require a disjoint incremental exact gain. Private synthetic inputs only.
"""
from agree510 import Path,shutil,subprocess,sub,ThreadPoolExecutor,json,os,fixture,bits,src

def build():
    root=Path('adjacent511')
    shutil.copytree('agree510',root)
    h=root/'m110d/appd_walsh.h'
    s=sub(h.read_text(),'inline thread_local int probe_mode=0;',
          'inline thread_local int probe_mode=0,split_vote=0;')
    s=sub(s,'                bool change=win[0]!=initial;', '''                split_vote=0;
                for(int k=0;k<4;k++)split_vote|=ties[k]!=1 || win[k]!=win[0];
                bool change=win[0]!=initial;''')
    s=sub(s,'    bool recovery_delay_measured = false;', '''    bool recovery_delay_measured = false;
    int through=-1;
    const int limit=std::getenv("LIMIT511")?std::atoi(std::getenv("LIMIT511")):0;''')
    s=sub(s,'            if(v!=refined && alt_wins){','''            bool eligible=v!=refined && alt_wins;
            if(idx>=0 && idx<limit && (eligible || idx<=through)){''')
    s=sub(s,'                    use_predict=true;', '''                    split_vote=-1;
                    use_predict=true;''')
    s=sub(s,'                probe_mode=0;',r'''                if(!d){
                    if(split_vote<0)std::abort();
                    std::fprintf(stderr,"window %d %d %d\n",idx,int(eligible),split_vote);
                    if(eligible && split_vote && std::getenv("EXTEND511"))through=idx+2;
                }
                probe_mode=0;''')
    h.write_text(s)
    subprocess.run(['g++','-O2','-std=c++17','-pthread','-Iadjacent511','-DM110D_WALSH_FING_THR=2.0',
                    'adjacent511/bench.cpp','-o','adjacent511/probe'],check=True)

def test(t):
    seed,fade,n,mode,snr=t
    env={k:v for k,v in os.environ.items() if not k.endswith(('479','510','511'))}
    env.update(FADE479=str(fade),NOISE479=str(n))
    def arm():
        p=subprocess.run(['adjacent511/probe',str(seed),'short',str(snr),'-75','-20','.5','-6',
                          '300','2700',mode,'0'],env=env,capture_output=True,text=True,check=True,timeout=240)
        ref,data=p.stdout.splitlines()
        assert ref==fixture(seed)
        a=data.split(' ')
        def rows(tag):
            return [list(map(int,l.split()[1:])) for l in p.stderr.splitlines() if l.startswith(tag+' ')]
        return (a[1:6],a[-1],[l for l in p.stderr.splitlines() if l.startswith('word ')]),int(a[9]),rows('agree'),rows('window')
    base,cpu,r,w=arm()
    assert not r and not w
    hdr,data,_=base
    ref=''.join(format(int(c,16),'04b') for c in fixture(seed))
    obs=''.join(format(int(c,16),'04b') for c in data)
    eom=int(hdr[3])
    limit=eom//40 if hdr[1:3]==['1','1'] and eom==len(obs) else 0
    def label(v):return 'M' if hdr[2]=='0' else 'E' if mode!='null' and hdr[1]=='1' and eom==len(ref) and v==ref else 'W'
    def err(v):return sum(a!=b for a,b in zip(v,ref)) if mode!='null' and len(v)==len(ref) else None
    result=[t,eom,limit,[label(obs),err(obs),cpu]]
    env.update(SHADOW479='1',LIMIT511=str(limit))
    anchors={}
    for extended in (False,True):
        if extended:env['EXTEND511']='1'
        decoded,cpu,r,w=arm()
        assert decoded==base and len(r)==len(w)
        out=obs
        details=[]
        through=-1
        for row,(i,eligible,split) in zip(r,w):
            idx,change,initial,*wins=row
            l=i*40
            assert idx==i and 0<=i<limit and bits(initial)==obs[l:l+40]
            if eligible:
                if extended:assert anchors[i]==row
                else:anchors[i]=row
                if split:through=i+2
            else:assert extended and i<=through
            if change:
                assert not split and len(set(wins))==1
                out=out[:l]+bits(wins[0])+out[l+40:]
            details.append([i,eligible,split,change,sum(a!=b for a,b in zip(obs[l:l+40],out[l:l+40]))])
        assert set(anchors)=={i for i,a,_ in w if a}
        result.append([label(out),err(out),cpu,details])
    return result

def fresh():
    s=src.replace('4791001','5106103').replace('5100001','5114001').replace('5100128','5114128')
    s=s.replace('6*5120','4*5120').replace('i<40','i<120').replace('e/40','e/120')
    Path('adjacent511/profile.cpp').write_text(s)
    subprocess.run(['g++','-O2','-std=c++17','-Iadjacent511','adjacent511/profile.cpp','-o','adjacent511/profile'],check=True)
    fades=[int(l.split()[0]) for l in subprocess.check_output(['adjacent511/profile'],text=True).splitlines()]
    seeds=[s for s in range(5115001,5116001) if len(fixture(s))==90][:4]
    assert len(fades)==len(seeds)==4
    return [(s,fades[i],5116001+i,m,snr) for i,s in enumerate(seeds)
            for m,snr in [('single',8),('single',3),('null',8)]]

def panel(jobs):
    with ThreadPoolExecutor(2) as pool:
        for row in pool.map(test,jobs):print(json.dumps(row),flush=True)

if __name__=='__main__':
    build()
    panel([(5107032,5106103,5113003,'single',8),(5107189,5106089,5108004,'single',8),
           (4790011,4790011,4790011,'single',-1),(4793197,4790011,4790011,'single',-1)])
