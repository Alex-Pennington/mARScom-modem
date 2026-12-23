# SPDX-License-Identifier: GPL-3.0-or-later
"""Private WID 0 timing overlays, per-case traces and zero-delay lists.
Record a configurable block range and one neighbor on either side.
Require the unmodified factor-2 output and trace before scoring."""
from timing514 import hook, Path, sub, shutil, subprocess, os, fixture, np, Grid, chdir

root = Path('trace515')
history = [(seed,4790011,4790011,-1,6,8) for seed in (4790011,4793197)]
controls = [(5115109,5114124,5116004,3,4,4),
            (5101117,5100033,5102001,-1,6,6),
            (5107175,5106014,5108003,-1,6,6)]

def build():
    shutil.copytree('auditshift510',root,ignore=shutil.ignore_patterns('probe','b2','b4','check'))
    (root/'private').mkdir(mode=0o700)
    h = root/'m110d/appd_walsh.h'
    trace = sub(hook,'idx514>=7 && idx514<=9','idx514>=low515-1 && idx514<=high515+1')
    trace = sub(trace,'timing514/private/','./')
    at = '        const double recovery_timing = tau;'
    s = sub(h.read_text(),at,at+'''
        int low515=std::atoi(std::getenv("LOW515"));
        int high515=std::atoi(std::getenv("HIGH515"));
    '''+trace)
    s = sub(s,'if(idx==std::atoi(std::getenv("BLOCK510"))){','if(idx>=low515 && idx<=high515){')
    h.write_text(s)
    subprocess.run(['g++','-O2','-std=c++17','-pthread','-Itrace515','-DM110D_WALSH_FING_THR=2.0',
                    'trace515/bench.cpp','-o','trace515/probe'],check=True)

def folder(t):
    return root/'private'/'-'.join(map(str,t))

def execute(t,mode='single',shadow=False):
    seed,fade,n,snr,lo,hi=t
    env={k:v for k,v in os.environ.items() if not k.endswith(('479','510','511','512','513','514','515'))}
    env.update(FADE479=str(fade),NOISE479=str(n),LOW515=str(lo),HIGH515=str(hi))
    if shadow:
        env['SHADOW479']='1'
        dest=folder(t)
        (dest/'grid510/private').mkdir(mode=0o700,parents=True)
        probe=(root/'probe').resolve()
    else:
        dest=None
        probe=Path('replay512/probe')
    p=subprocess.run([probe,str(seed),'short',str(snr),'-75','-20','.5','-6','300','2700',mode,'0'],
                     env=env,cwd=dest,capture_output=True,text=True,check=True,timeout=180)
    ref,data=p.stdout.splitlines()
    assert ref==fixture(seed) and len(ref)==90
    a=data.split(' ')
    rows=[l.split()[1:] for l in p.stderr.splitlines() if l.startswith('word ')]
    return (a[1:9],a[-1],rows),int(a[9])/1e9,int(a[13])

def load(t,i):
    with chdir(folder(t)):
        z=Grid(t,i)
    adjacent=[]
    for j in range(i-1,i+2):
        path=folder(t)/f'{t[2]}-{j}'
        x,a,b,c,d=np.fromfile(path,'f8').reshape(2496,5).T
        assert np.max(abs(x-x[0]-np.arange(z.count)*2))<1e-9
        if j==i:assert np.max(abs(z.y[[1,3]]-[a+1j*b,c+1j*d]))<1e-10
        adjacent.append((x[0],a+1j*b))
    return z,adjacent

def capture(t,stock=None):
    if stock is None:stock=execute(t)
    replay,cpu,rss=execute(t,shadow=True)
    baseline=stock[0]
    assert replay[0][:5]==baseline[0][:5] and replay[1:]==baseline[1:]
    # Each shadow list calls walsh_recover once, counting any proposed edit.
    probes=len(list((folder(t)/'grid510/private').iterdir()))
    assert int(replay[0][5])-int(baseline[0][5])==probes
    assert 0<=int(replay[0][6])-int(baseline[0][6])<=probes
    assert replay[0][7]==baseline[0][7]
    hdr,data,rows=replay
    assert hdr[:4]==['1','1','1','360'] and len(data)==90
    errors=(int(data,16)^int(fixture(t[0]),16)).bit_count()
    print(t,'errors',errors,'rows',[r for r in rows if t[4]<=int(r[0])<=t[5]],
          'CPU',stock[1],cpu,'RSS KiB',stock[2],rss,flush=True)
    return rows

if __name__=='__main__':
    build()
    for t in history+controls:capture(t)
