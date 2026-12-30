# SPDX-License-Identifier: GPL-3.0-or-later
"""Score marker-shaped rivals on complete words that contain no marker."""
from decoy603an import (instrument,change,build,run,targets,pack,Path,sys,
                        TemporaryDirectory,best)
from marker603ak import trace


def inspect(s):
    start = s.index('inline std::vector<int> walsh_recover(')
    body = s[s.index('constexpr int channels = 40;',start):s.index('    auto pack =',start)]
    body = change(body,'if (count < step) return original;', 'if(count<step) std::abort();')
    predict = s[s.index('    auto predict=',start):s.index('    if(best.second!=initial)',start)]
    sweep = instrument(s)
    sweep = sweep[sweep.index('                    for(unsigned x=0;x<256;++x){'):
                  sweep.index('                    if(take)return alt;')]
    helper = '''
inline void probe603ao(const WalshInput& in,long block,double timing,int delay,
                      const ConvCode& code,int increment,uint64_t word){
    '''+body+predict+'''
    double f0=score(word), p0=predict(word,0);
    std::fprintf(stderr,"Observed %ld %llu %a %a\\n",block,
                 (unsigned long long)word,f0,p0);
'''+sweep+'}\n'
    s = trace(s)
    k = 'template<class Trainer>\ninline std::vector<int> walsh_recover('
    s = change(s,k,helper+k)
    k = '        if (weak_block && v != refined) break;'
    return change(s,k,r'''
        if(trial603 && ip->input_bits==40){
            uint64_t w=0;
            for(int i=0;i<40;++i)w|=uint64_t(refined[i])<<i;
            probe603ao(in,pos-nsym*kWalshLen,recovery_timing,in.path_delay(),
                       code,ip->increment,w);
        }
'''+k)


def report(root,d,original):
    build(d,inspect)
    seen = set()
    for t,truth,_ in targets(root):
        seed = t[0]
        seen.add(seed)
        args = t[:-1]+['2']
        with TemporaryDirectory() as tmp:
            _,before,_ = run(args,1,Path(tmp)/'control',exe=original)
            _,after,log = run(args,1,Path(tmp)/'audit',exe=d/'probe')
        assert before==after and after[1]==truth
        obs = [l.split()[1:] for l in log if l.startswith('Observed ')]
        rows = [l.split()[1:] for l in log if l.startswith('Conditional ')]
        n = len(truth)//10
        assert len(obs)==n+1 and len(rows)==256*(n+1)
        for i,(_,w,f0,p0) in enumerate(obs):
            group = rows[i*256:(i+1)*256]
            for x,(idx,word,_,_) in enumerate(group):
                assert int(idx)==x and int(word)==pack(f'{x:02x}4b65a5b2',0)
            f,p = [best([float.fromhex(r[j]) for r in group]) for j in (2,3)]
            agree = f[0]==p[0] and min(f[2],p[2])>0
            strong = agree and f[2]>=.009376469 and p[2]>=.007440090
            if i<n:
                assert int(w)==pack(truth,i) and truth[10*i+2:10*i+10]!='4b65a5b2'
                print(seed,i,agree,strong,round(f[1]-float.fromhex(f0),8),
                      round(p[1]-float.fromhex(p0),8))
            else:
                assert agree and f[0]==int(truth[-2:],16)
                print(seed,'end leads',round(f[2],9),round(p[2],9))
    assert seen=={4804461,4808248}


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(*map(Path,sys.argv[1:]))
