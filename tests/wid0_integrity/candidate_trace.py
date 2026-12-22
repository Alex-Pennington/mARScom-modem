# SPDX-License-Identifier: GPL-3.0-or-later
"""Run after generate.py and position_replication.py. SHORT only."""
from rescore import sub,Path,shutil,subprocess,json,concurrent

def build():
    root=Path('candidate-trace')
    shutil.copytree('scratch',root,dirs_exist_ok=True)
    h=root/'m110d/appd_walsh.h'
    s=h.read_text()
    s=sub(s,'inline std::vector<int> walsh_recover(','''inline std::vector<int> transmitted;
inline uint64_t reference=0;
inline int distance_to_ref(const std::vector<int>& path){
    int errors=0;
    for(int j=0;j<40;j++) errors+=path[j]!=int((reference>>j)&1);
    return errors;
}
inline std::vector<int> walsh_recover(''')
    s=sub(s,'const uint64_t initial = pack(original);','''int listed=0;
    for(auto p:ranked) listed+=(p.second==reference);
    const uint64_t initial = pack(original);''')
    s=sub(s,'std::vector<int> result(channels);',r'''int rank=0, nearest=40, near8=40;
    for(size_t i=0;i<ranked.size();++i){
        if(ranked[i].second==reference && !rank) rank=int(i+1);
        int dist=__builtin_popcountll(ranked[i].second^reference);
        nearest=std::min(nearest,dist);
        if(i<8) near8=std::min(near8,dist);
    }
    std::fprintf(stderr,"SEARCH %d %d %d %d %.9f %.9f %d\n",listed,rank,nearest,near8,score(reference),best.first,delay);
    std::vector<int> result(channels);''')
    s=sub(s,'// Deep fades can leave',r'''int idx=int((pos-in.start_sym)/(nsym*kWalshLen))-1;
        if(nsym!=40 || (idx+1)*40>int(transmitted.size())) std::abort();
        reference=0;
        for(int j=0;j<40;j++) reference|=uint64_t(transmitted[40*idx+(j+6)%40])<<j;
        std::fprintf(stderr,"BLOCK %d %d %d %.7f %d %d\n",idx,distance_to_ref(v),distance_to_ref(refined),bq,alt_wins,weak_block);
        // Deep fades can leave''')
    s=sub(s,'v = std::move(refined);',r'''std::fprintf(stderr,"FINAL %d\n",distance_to_ref(refined));
        v = std::move(refined);''')
    s=sub(s,'if (recovery_delay)\n                refined',r'''std::fprintf(stderr,"DELAY %d\n",recovery_delay);
            if (recovery_delay)
                refined''')
    h.write_text(s)
    b=root/'bench.cpp'
    b.write_text(sub(b.read_text(),'const auto code = ConvCode::make(false);','transmitted=bits; const auto code = ConvCode::make(false);'))
    subprocess.run(['g++','-O2','-std=c++17','-pthread','-Icandidate-trace','-DM110D_WALSH_FING_THR=2.0',str(b),'-o',str(root/'check')],check=True)

def trace(row):
    seed,snr,hz,ppm,expected,_=row
    args=[str(seed),'short',str(snr),str(hz),str(ppm)]
    def run(exe):
        return subprocess.run([exe,*args],capture_output=True,text=True,check=True,timeout=120)
    p=run('candidate-trace/check')
    if p.stdout!=run('scratch/b2').stdout:raise ValueError('stock mismatch')
    truth,meta,got=p.stdout.splitlines()
    errors=sum((a^b).bit_count() for a,b in zip(bytes.fromhex(truth),bytes.fromhex(got)))
    if expected!='W'+str(errors) or int(meta.split()[3])!=len(truth)*4: raise ValueError(row)
    events=[]
    for l in p.stderr.splitlines():
        if l.startswith('BLOCK '): block=l
        if l.startswith(('SEARCH ','DELAY ')): block+=' '+l
        if l.startswith('FINAL ') and l!='FINAL 0':events.append(block+' '+l)
    return seed,errors,events
if __name__=='__main__':
    build()
    rows=list(map(json.loads,Path('position_replication.jsonl').read_text().splitlines()))
    cases=[r for r in rows if r[4].startswith('W')]
    if len(cases)!=6:raise ValueError('unexpected cohort')
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        for result in pool.map(trace,cases):print(result,flush=True)
