# SPDX-License-Identifier: GPL-3.0-or-later
"""Scratch SHORT diagnostic after span476.build. No on-air or production changes.
Arm 0 stock, arm 1 defers extra recovery until stock EOM. Use only whole
payload blocks. Reject any first-marker shift. Compare payload and endpoint,
not internal confidence fields, which remain stock. Stop on any exact loss,
new wrong or null accept. 4770001..04 are disjoint sanity controls only."""
from span476 import Path,sub,shutil,subprocess,score,json,fixture,ThreadPoolExecutor

def build():
    root=Path('deferred')
    shutil.copytree('span476',root)
    h=root/'m110d/appd_walsh.h'
    s=sub(h.read_text(),'    std::vector<int> outbits;',r'''    std::vector<int> outbits;
    struct Job {
        long sym;
        size_t offset;
        double timing;
        std::vector<double> a,b;
        std::vector<int> word;
    };
    std::vector<Job> jobs;''')
    s=sub(s,'        extra=use_predict && !alt_wins;',r'''        extra=false;
        auto before=refined;
        const size_t offset=outbits.size()+pending.size();
        if(use_predict && !weak_block && !alt_wins && bq<0.32 && ip->input_bits==40)
            jobs.push_back({pos-nsym*kWalshLen,offset,recovery_timing,s1,s2,refined});''')
    s=sub(s,'        if (weak_block && v != refined) break;',r'''        if(!use_predict){
            std::fprintf(stderr,"word %zu %.7f %d %d %d ",offset,bq,alt_wins,weak_block,recovery_delay);
            for(auto p:{&v,&before,&refined}){
                for(int i=0;i<40;i++)std::fputc('0'+p->at((i+34)%40),stderr);
                std::fputc(' ',stderr);
            }
            std::fputc('\n',stderr);
        }
        if (weak_block && v != refined) break;''')
    s=sub(s,'    r.end_sym = accepted_end;',r'''    if(use_predict && !jobs.empty()){
        int tried=0;
        if(r.eom){
            auto edits=outbits;
            for(const auto& j:jobs){
                if(j.offset+40>size_t(r.eom_bit))continue;
                if(!recovery_delay_measured){
                    recovery_delay=in.path_delay();
                    recovery_delay_measured=true;
                }
                if(!recovery_delay)break;
                ++tried;
                extra=true;
                auto word=walsh_recover(in,j.sym,j.timing,recovery_delay,j.a,j.b,code,j.word,ip->increment);
                extra=false;
                for(int i=0;i<40;i++)edits.at(j.offset+i)=word.at((i+34)%40);
            }
            RxResult chk;
            if(walsh_find_eom(edits,chk) && chk.eom_bit==r.eom_bit)outbits.swap(edits);
        }
        std::fprintf(stderr,"deferred %zu %d\n",jobs.size(),tried);
    }
    r.end_sym = accepted_end;''')
    h.write_text(s)
    subprocess.run(['g++','-O2','-std=c++17','-pthread','-Ideferred','-DM110D_WALSH_FING_THR=2.0',
                    'deferred/bench.cpp','-o','deferred/probe'],check=True)

def test(t):
    p=subprocess.run(['deferred/probe',str(t[0]),'short',*map(str,t[1:])],
                     capture_output=True,text=True,check=True,timeout=240)
    ref,*lines=p.stdout.splitlines()
    assert ref==fixture(t[0]) and ''.join(x[0] for x in lines)==t[-1]
    bits=''.join(f'{b:08b}' for b in bytes.fromhex(ref))
    arms=[]
    for x in sorted(lines):
        *f,data=x.split(' ')
        arms.append([*map(int,f[1:]),data])
    a,b=arms
    assert a[:5]==b[:5]
    outcome=score([t,ref,arms])[:2]
    info=dict(seed=t[0],mode=t[8],snr=t[1],out=outcome,changed=a[-1]!=b[-1],
              end=a[3] if a[2] else -1,jobs=[0,0],bad=[])
    for l in p.stderr.splitlines():
        if l.startswith('deferred '):info['jobs']=list(map(int,l.split()[1:]))
        if not l.startswith('word ') or not a[2] or t[8]=='null':continue
        _,start,q,alt,weak,delay,*words=l.split()
        i=int(start)
        truth=bits[i:i+40]
        errors=[sum(u!=v for u,v in zip(truth,w)) for w in words]
        if errors[-1]:
            assert a[3]==len(bits) and words[-1][:len(truth)]==''.join(f'{c:08b}' for c in bytes.fromhex(a[-1]))[i:i+40]
            info['bad'].append([i//40,float(q),int(alt),int(weak),int(delay),errors])
    return info

def screen():
    focus=[[4750003,-3,75,20,.5,-6,300,2700,'dual','01'],
           [4730005,-3,75,20,1,6,300,2700,'dual','01'],
           [4760008,-3,-75,-20,1,6,300,2700,'single','01']]
    focus.extend([[4760002,n,-75,-20,1,6,300,2700,m,'10']
                  for m,n in [('dual',-3),('single',-3),('dual',8),('null',-3)]])
    fresh=[[4770001+j,n,75*k,20*k,[.5,1,1,2][j],[0,6,-6,0][j],300,2700,m,
            '01' if j%4 in (0,3) else '10'] for j in range(4) for k in [(-1)**j]
           for m,n in [('dual',-3),('dual',8),('single',-3),('null',-3)]]
    with ThreadPoolExecutor(4) as pool:
        for cases in [focus,fresh]:
            for r in pool.map(test,cases):
                print(json.dumps(r),flush=True)
                if r['out'] in ('EW','EM','MW') or (r['mode']=='null' and r['out']!='MM'):
                    raise RuntimeError('reject')
if __name__=='__main__':
    build()
    screen()
