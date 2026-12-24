# SPDX-License-Identifier: GPL-3.0-or-later
"""Build in private scratch after fast531. Return stock, recording separate
measured and fitted lag proposals only on native missing-delay calls."""
from pathlib import Path
from shutil import copytree
from fast531 import fastdir, change, compile_probe

dest = Path('probe532')


def build():
    dest.mkdir(mode=0o700)
    for folder in ('channel','m110d'):
        copytree(fastdir/folder,dest/folder)
    b = (fastdir/'bench.cpp').read_text()
    b = '''inline int peak532, fitted532;
inline double ratio532, lags532[5];
inline long long search532;
''' + b
    key = '        for(auto& g:gains531)'
    b = change(b,key,r'''
        std::printf("guard %d %d %.17g %.17g\n",peak532,fitted532,ratio532,lags532[0]);
        std::printf("guard %.17g %.17g %.17g %.17g\n",lags532[1],lags532[2],lags532[3],lags532[4]);
''' + key)
    b = change(b,'pre_ns,parent_ns,local_ns,vote_ns,peak',
               'pre_ns,parent_ns,search532,vote_ns,peak')
    (dest/'bench.cpp').write_text(b)
    rx = dest/'m110d/appd_rx.h'
    s = change(rx.read_text(),'        if(path_delay && size531){',r'''
        // Keep the original threshold, plateau and exclusion rules.
        if(!path_delay && size531 && profile[radius]>0){
            double height=0;
            for(int lag=1-radius;lag<radius;++lag){
                int k=radius+lag;
                if(std::abs(lag)<2*sps_ || profile[k]<=height ||
                   profile[k]<=profile[k-1] || profile[k]<=profile[k+1])continue;
                height=profile[k];
                peak532=lag;
            }
            if(!peak532)return 0;
            ratio532=height/profile[radius];
            if(ratio532>0.45+1e-12)std::abort();
''')
    s = change(s,'interp(q-t-4*path_delay)','interp(q-t-4*peak532)')
    key = '                gains531[1][f]=(test[0][f]-test[nested][f])/energy;'
    s = change(s,key,key+r'''
                lags532[0]=peak532+(shared-5)*.25;
                lags532[f+1]=peak532+(nested-5)*.25;''')
    key = '            pre_ns+=stamp()-start;'
    s = change(s,key,r'''
            bool pass=true;
            for(auto& g:gains531)for(double v:g)pass&=std::isfinite(v) && v>0;
            for(double v:lags532)pass&=std::lround(v)==std::lround(lags532[0]);
            if(pass)fitted532=std::lround(lags532[0]);
''' + key)
    rx.write_text(s)
    h = dest/'m110d/appd_walsh.h'
    w = change(h.read_text(),'if(size531 && best.second!=initial){','if(fitted532){')
    key = '            if (recovery_delay)\n                refined = walsh_recover'
    w = change(w,key,r'''
            if(!recovery_delay && fitted532){
                // Keep stock tracking, parser and recovery counters intact.
                const auto start=stamp();
                int calls=recoveries, edits=changes;
                auto saved=recovery_ns;
                for(int arm=0;arm<2;arm++){
                    if(arm && peak532==fitted532)break;
                    auto n=proposals.size();
                    auto alt=walsh_recover(in,pos-nsym*kWalshLen,recovery_timing,
                            arm?peak532:fitted532,s1,s2,code,refined,ip->increment);
                    if(proposals.size()!=n+1)std::abort();
                    auto& rec=proposals.back();
                    if(rec.index<0 || rec.index>=1000)std::abort();
                    for(int j=0;j<40;j++)if(alt[j]!=int((rec.stock>>j)&1))std::abort();
                    // Both alternatives must be strictly worse at each offset.
                    // A parent identical to a comparator cannot beat it.
                    if(rec.pick!=rec.parent || rec.stock==rec.parent)
                        rec.pick=rec.refined;
                    rec.index+=arm*1000;
                }
                recoveries=calls;changes=edits;recovery_ns=saved;
                search532+=stamp()-start;
            }
''' + key)
    # If predictions disagree, fast531 defaults to its forced recovery word.
    # The test above maps both disagreement and a tie with that word to stock.
    h.write_text(w)
    compile_probe(dest)


if __name__=='__main__':
    build()
