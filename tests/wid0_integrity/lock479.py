# SPDX-License-Identifier: GPL-3.0-or-later
"""Selected zero-block exits. Run after model479.build(), stock arm.
Intervene after clock fit only on nine-fixed locks, preserving frame index.
No candidate choice uses transmitted bits. Control timing is offline only."""
from model479 import Path,shutil,subprocess,sub,fixture,ThreadPoolExecutor,os,json

def build():
    root=Path('lock479')
    shutil.copytree('model479',root)
    h=root/'m110d/appd_rx.h'
    s=sub(h.read_text(),'        r.clock_ppm = (rate_ - 1) * 1e6;',r'''        long idx=std::lround((t0_-1920.)/2304.);
        if(nfixed_==9){
            if(auto p=std::getenv("RATE479"))rate_=std::atof(p);
            if(auto p=std::getenv("START479"))t0f_=std::atof(p)+idx*2304*rate_-t0_;
            if(auto p=std::getenv("FREQ479"))fo_=std::atof(p);
        }
        r.clock_ppm = (rate_ - 1) * 1e6;
        std::fprintf(stderr,"lock %d %ld %ld %.12f %.12f %.10f %d\n",
            nfixed_,t0_,idx,spos(-idx*sf_len_),rate_,fo_,int(pts.size()));''')
    s=sub(s,'        if (!acquire_and_read(r)) return r;',r'''        bool read=acquire_and_read(r);
        std::fprintf(stderr,"read %d %d %d %d %d %d %d %.7f %.10f %.6f",
            read,r.wid.raw,r.wid.waveform,r.wid.interleaver,r.wid.constraint,r.wid.checksum_ok,
            r.superframes_seen,r.preamble_start_sample,fo_,read?spos(data_start_sym_):-1.);
        for(int c:r.counts)std::fprintf(stderr," %d",c);
        std::fprintf(stderr,"\n");
        if (!read) return r;''')
    s=sub(s,'            if (!ok) { parity_all = false; continue; }',r'''            std::fprintf(stderr,"count %ld %.5f %d %d\n",m,q,b,ok?cnt:-1);
            if (!ok) { parity_all = false; continue; }''')
    s=sub(s,'        if (!wid.checksum_ok || wid.waveform != 0) return false;',r'''        std::fprintf(stderr,"joint %d %ld\n",raw,terminal);
        if (!wid.checksum_ok || wid.waveform != 0) return false;''')
    h.write_text(s)
    h=root/'m110d/appd_walsh.h'
    s=sub(h.read_text(),'        const bool weak_block = bq < 0.25;',r'''        const bool weak_block = bq < 0.25;
        if(!r.blocks_decoded || weak_block)
            std::fprintf(stderr,"quality %d %.8f %d\n",r.blocks_decoded,bq,alt_wins);''')
    h.write_text(s)
    b=root/'bench.cpp'
    b.write_text(sub(b.read_text(),'        auto cpu=stamp()-c,wall=stamp(CLOCK_MONOTONIC)-w;',r'''        std::fprintf(stderr,"exit %d %s\n",int(r.end_by_input),r.payload_skip_reason.c_str());
        auto cpu=stamp()-c,wall=stamp(CLOCK_MONOTONIC)-w;'''))
    subprocess.run(['g++','-O2','-std=c++17','-pthread','-Ilock479','-DM110D_WALSH_FING_THR=2.0',
                    'lock479/bench.cpp','-o','lock479/probe'],check=True)

def run(n,env=None,exe='lock479/probe',seed=4793058,fade=4791001,mode='single',snr=-1):
    e={k:v for k,v in os.environ.items() if not k.endswith('479')}
    e.update(FADE479=str(fade),NOISE479=str(n))
    e.update(env or {})
    p=subprocess.run([exe,str(seed),'short',str(snr),'-75','-20','.5','-6','300','2700',mode,'0'],
                     env=e,capture_output=True,text=True,check=True,timeout=180)
    ref,data=p.stdout.splitlines()
    assert ref==fixture(seed)
    a=data.split(' ')
    label='M' if a[3]=='0' else 'E' if mode!='null' and a[2]=='1' and int(a[4])==len(ref)*4 and a[-1]==ref else 'W'
    errors=(int(a[-1],16)^int(ref,16)).bit_count() if len(a[-1])==len(ref) else None
    return [n,label,int(a[4]),int(a[5]),errors,p.stderr.splitlines()]

cases=[4794001,4794002,4794003,4794005,4794006,4794008]
def control(base):
    lock=[l.split() for l in base[5] if l.startswith('lock ')][-1]
    assert lock[1]=='9'
    return dict(zip(['START479','RATE479','FREQ479'],lock[4:7]))

if __name__=='__main__':
    build()
    with ThreadPoolExecutor(3) as pool:
        base=list(pool.map(run,cases))
        for row in base:print(json.dumps(row),flush=True)
        assert ''.join(r[1] for r in base)=='EMWMMM'
        c=control(base[0])
        for row in pool.map(lambda n:run(n,{'START479':c['START479']}),cases):
            print(json.dumps(row),flush=True)
