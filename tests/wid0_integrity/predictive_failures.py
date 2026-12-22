# SPDX-License-Identifier: GPL-3.0-or-later
"""Explain paired changes externally without injecting reference words."""
from predictive_panel import *
def build_diag():
    out=Path('predictive-diagnostic')
    shutil.copytree(root,out,dirs_exist_ok=True)
    h=out/'m110d/appd_walsh.h'
    s=sub(h.read_text(),'if(cv<=0){',r'''std::fprintf(stderr,"D %ld %d %.9g %.9g %llu %llu\n",
                (block-in.start_sym)/(channels*kWalshLen),delay,best.first-score(initial),cv,
                (unsigned long long)initial,(unsigned long long)best.second);
            if(cv<=0){''')
    h.write_text(s)
    subprocess.run(['g++','-O2','-std=c++17','-pthread','-Ipredictive-diagnostic',str(out/'bench.cpp'),'-DM110D_WALSH_FING_THR=2.0','-o',str(out/'check')],check=True)
def explain(row):
    t,(a,b)=row
    p=subprocess.run(['predictive-diagnostic/check',str(t[0]),'short',*map(str,t[1:-1]),'10'],capture_output=True,text=True,check=True,timeout=180)
    truth,y,x=p.stdout.splitlines()
    for l,r in [(x,a),(y,b)]:
        *f,v=l.split(' ')
        assert v==r[-1] and list(map(int,f[1:9]))==r[1:9]
    bits=''.join(format(x,'08b') for x in bytes.fromhex(truth+'4b65a5b2'))
    bits+='0'*(-len(bits)%40)
    def errors(w):return [(j//5,(int(w[j*2:j*2+10],16)^int(truth[j*2:j*2+10],16)).bit_count()) for j in range(0,min(len(w),len(truth))//2,5) if w[j*2:j*2+10]!=truth[j*2:j*2+10] and j*2+10<=len(truth)]
    events=[]
    for l in p.stderr.splitlines():
        if not l.startswith('D '):continue
        _,i,delay,margin,cv,u,v=l.split()
        i=int(i)
        if i<0 or i*40>=len(bits):continue
        ref=sum(int(bits[40*i+(j+6)%40])<<j for j in range(40))
        events.append([i,int(delay),float(margin),float(cv),(int(u)^ref).bit_count(),(int(v)^ref).bit_count()])
    def bad(w):
        return sum((u^v).bit_count() for u,v in zip(bytes.fromhex(truth),bytes.fromhex(w)))
    return t[0],a[0]+b[0],len(truth)*4,a[4],b[4],bad(a[-1]),bad(b[-1]),errors(b[-1]),events
if __name__=='__main__':
    build_diag()
    for row in map(json.loads,open('predictive.jsonl')):
        if row[1][0][0]!=row[1][1][0]:print(explain(row),flush=True)
