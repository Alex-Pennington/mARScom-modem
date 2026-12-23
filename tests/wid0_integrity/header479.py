# SPDX-License-Identifier: GPL-3.0-or-later
"""After lock479.build(). Only selected SHORT traces.
Observe predicted count and WID on three frames. Compare frequency only,
forced correct nine-fixed ID (exposure diagnostic only), and a blind
normalized three-frame noncoherent vote on count 2. Keep all output private."""
from lock479 import Path,shutil,subprocess,sub,run,ThreadPoolExecutor,os,json,cases,control

def build():
    root=Path('header479')
    shutil.copytree('lock479',root)
    h=root/'m110d/appd_rx.h'
    s=sub(h.read_text(),'        r.wid = wid_from_bits(d);',r'''        if(!rake && nfixed_==9 && seen.size()==1 && first_c==2 &&
           spos(last_sf+3*sf_len_)<double(y_.size())){
            double totals[kWidSyms][4]{};
            for(int i=0;i<3;i++){
                long sf=last_sf+i*sf_len_;
                int raw=0,field=0,ct=-1;
                for(int s=0;s<kCountSyms;s++){
                    double sc[4];
                    walsh_scores_rake(sf,sf+(nfixed_+s)*kWalshLen,s,kCountPN,sc);
                    field=4*field+int(std::max_element(sc,sc+4)-sc);
                }
                if(!count_from_bits(field,ct))ct=-1;
                for(int s=0;s<kWidSyms;s++){
                    double sc[4];
                    walsh_scores_rake(sf,sf+(nfixed_+kCountSyms+s)*kWalshLen,s,kWidPN,sc);
                    raw=4*raw+int(std::max_element(sc,sc+4)-sc);
                    double total=sc[0]+sc[1]+sc[2]+sc[3];
                    for(int k=0;k<4;k++)totals[s][k]+=sc[k]/(total+1e-12);
                }
                std::fprintf(stderr,"frame %d %.6f %d %d\n",i,corr_at(spos(sf),fixed_chips_),ct,raw);
            }
            int vote=0;
            for(auto& row:totals)vote=4*vote+int(std::max_element(row,row+4)-row);
            std::fprintf(stderr,"ids %d %d\n",d,vote);
            if(std::getenv("KNOWN479"))d=17;
            if(std::getenv("VOTE479") && !wid_from_bits(d).checksum_ok && vote==17)d=vote;
        }
        r.wid = wid_from_bits(d);''')
    h.write_text(s)
    subprocess.run(['g++','-O2','-std=c++17','-pthread','-Iheader479','-DM110D_WALSH_FING_THR=2.0',
                    'header479/bench.cpp','-o','header479/probe'],check=True)

def test(args):
    n,env=args
    r=run(n,env,'header479/probe')
    trace=r[-1]
    r[-1]=[l for l in trace if l.startswith(('read ','exit ','quality '))]
    j=next((i for i,l in enumerate(trace) if l.startswith('ids ')),None)
    return [n,list(env),*r[1:],trace[j-3:j+1] if j is not None else []]

if __name__=='__main__':
    build()
    c=control(run(4794001))
    with ThreadPoolExecutor(3) as pool:
        for row in pool.map(test,[(n,e) for e in [{'KNOWN479':'1'},{'FREQ479':c['FREQ479']},{'VOTE479':'1'}]
                                  for n in cases]):
            print(json.dumps(row),flush=True)
