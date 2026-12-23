# SPDX-License-Identifier: GPL-3.0-or-later
"""Attribution for 5143002. Is a new list needed? Also estimate the
fixed-list noise crossing for the 5138004 diagnostic oracle."""
from timing514 import os,subprocess,fixture,chdir,Grid,samples,root,pair,np,cached,Path
from cross514 import shift,predict,evaluate,words
from common514 import common,smooth,score,trial
from list514 import audit,reference,search,digits
from cross513 import fit,original,grid,first,apply

case=(5142094,5141021,5143002,3)

def capture():
    seed,fade,n,snr=case
    (root/'grid510/private').mkdir(mode=0o700,parents=True)
    env={k:v for k,v in os.environ.items() if not k.endswith(('479','510','511','512','513','514'))}
    env.update(FADE479=str(fade),NOISE479=str(n),SHADOW479='1',BLOCK510='8')
    probe=Path('auditshift510/probe').resolve()
    p=subprocess.run([probe,str(seed),'short',str(snr),'-75','-20','.5','-6','300','2700','single','0'],
                     env=env,cwd=root,capture_output=True,text=True,check=True,timeout=180)
    ref,data=p.stdout.splitlines()
    a=data.split(' ')
    assert ref==fixture(seed) and a[1:5]==['1','1','1','360']
    assert (int(ref,16)^int(a[-1],16)).bit_count()==23

def explain():
    with chdir(root):z=Grid(case,8)
    n=case[2]
    _,v,b=samples(n,8)
    assert np.max(abs(z.y[[1,3]]-[v,b]))<1e-10
    bank=shift(z)
    t,est=predict(z,n,bank)
    truth=reference(case[0],z)
    print('original list size, nearest errors',z.N,int(z.errors[:-1].min()))
    for key,k in est.items():
        x=[]
        for i in (7,8,9):
            ti,v,_=samples(n,i)
            x.extend(common(z,bank(ti-(t-k+(i-8)*5120)),v))
        A=bank(k)
        g=smooth(z,np.array(x))
        s=score(z,A*g,z.y[1])
        print(key,round(float(k),5),'per-path',evaluate(z,A),'common old/new',
              int(z.errors[s[:-1].argmax()]),audit(A*g,z.y[1],truth),flush=True)

def crossing():
    n=pair[1]
    z=cached(n)
    A,_,ref=trial(z,n)
    truth=reference(z.key[0],z)
    W=fit(original(grid(first))[:8])
    for name,F in [('raw',lambda a:a),('white',lambda a:apply(a,W))]:
        U=F(A*ref)
        y,clean=F(z.y[[1,3]])
        bits,v,s=search(U,y)
        i=np.flatnonzero((bits==truth).all(1)).item()
        j=s.argmax()
        assert i!=j
        wave=U.reshape(40,4,-1)[np.arange(40),digits(bits[[i,j]])].sum(axis=1)
        def lead(obs):
            e=(abs(obs-wave)**2).sum(1)
            return e[0]-e[1]
        a,b=lead(clean),lead(y)
        assert abs(b-(s[j]-s[i]))<1e-9 and a<0<b
        alpha=-a/(b-a)
        assert abs(lead(clean+alpha*(y-clean)))<1e-9
        print(name,'normalized clean and observed rival lead, crossover',
              np.round([a/np.vdot(y,y).real,b/np.vdot(y,y).real,alpha],7).tolist())

if __name__=='__main__':
    capture()
    explain()
    crossing()
