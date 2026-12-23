# SPDX-License-Identifier: GPL-3.0-or-later
"""After header479.build(). Estimate WID phase from the received, parity-valid
count on one nine-fixed frame. Only a failed checksum can trigger a fallback.
KNOWN479 is for offline exposure tracing alone. No truth in COUNT479."""
from lock479 import Path,shutil,subprocess,sub,run,ThreadPoolExecutor,json,cases

def build():
    root=Path('count479')
    shutil.copytree('header479',root)
    h=root/'m110d/appd_rx.h'
    s=sub(h.read_text(),'            if(std::getenv("KNOWN479"))d=17;',r'''            int field=-1;
            for(int b=0;b<256;b++){
                int cnt;
                if(count_from_bits(b,cnt) && cnt==first_c)field=b;
            }
            if(field<0)std::abort();
            cplx gain{};
            for(int s=0;s<kCountSyms;s++){
                int dibit=(field>>(2*(kCountSyms-1-s)))&3;
                for(int j=0;j<kWalshLen;j++){
                    int chip=(kCountPN[pn_index(s,j,restart_)]+kWalsh4[dibit][j%4])%8;
                    gain+=sample(last_sf+(nfixed_+s)*kWalshLen+j)*std::conj(psk8(chip));
                }
            }
            int fresh=0;
            for(int s=0;s<kWidSyms;s++){
                double sc[4];
                walsh_scores(last_sf+(nfixed_+kCountSyms+s)*kWalshLen,s,kWidPN,gain,sc);
                fresh=4*fresh+int(std::max_element(sc,sc+4)-sc);
            }
            std::fprintf(stderr,"phase %d %d %.6f\n",d,fresh,std::arg(gain*std::conj(h_last_)));
            if(std::getenv("COUNT479") && !wid_from_bits(d).checksum_ok && fresh==17)d=fresh;
            if(std::getenv("KNOWN479"))d=17;''')
    h.write_text(s)
    h=root/'m110d/appd_walsh.h'
    s=sub(h.read_text(),'        if (weak_block && v != refined) break;',r'''        if(ip->input_bits==40){
            long idx=(pos-in.start_sym)/(nsym*kWalshLen)-1;
            int delta=0,errors=0;
            for(int j=0;j<40;++j){
                delta+=v[j]!=refined[j];
                if(size_t(idx*40+39)<audit_bits.size())
                    errors+=refined[j]!=audit_bits[idx*40+(j+6)%40];
            }
            std::fprintf(stderr,"word %ld %.7f %d %d %d\n",idx,bq,alt_wins,delta,errors);
        }
        if (weak_block && v != refined) break;''')
    h.write_text(s)
    subprocess.run(['g++','-O2','-std=c++17','-pthread','-Icount479','-DM110D_WALSH_FING_THR=2.0',
                    'count479/bench.cpp','-o','count479/probe'],check=True)

def trace(n,env):
    a=run(n,env,'count479/probe')
    words=[l.split()[1:] for l in a[-1] if l.startswith('word ')]
    phase=next((l for l in a[-1] if l.startswith('phase ')),None)
    if a[2]==360:
        assert len(words)==10 and sum(int(w[4]) for w in words[:9])==a[4]
    return [*a[:5],phase,[w for w in words if int(w[3]) or int(w[4]) or float(w[1])<.32]]

if __name__=='__main__':
    build()
    with ThreadPoolExecutor(3) as pool:
        for r in pool.map(lambda n:trace(n,{'KNOWN479':'1'}),cases):
            print(json.dumps(r),flush=True)
