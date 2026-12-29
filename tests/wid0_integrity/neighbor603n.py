# SPDX-License-Identifier: GPL-3.0-or-later
"""Independent signed delay fit on nearby unmodified words. No decision override."""
from pathlib import Path
import json
import math
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

from sign603 import image, MANIFEST, reduced, run
from order523 import change
from pool_worker import score


def build(d, cross=False):
    shutil.copytree('order523',d,ignore=shutil.ignore_patterns('probe'))
    f = d/'m110d/appd_walsh.h'
    s = f.read_text()
    start = s.index('inline std::vector<int> walsh_recover(')
    body = s[s.index('constexpr int channels = 40;',start):s.index('    auto pack =',start)]
    body = change(body,'if (count < step) return original;', 'if(count<step) std::abort();')
    body = change(body,'8 * in.sps + std::abs(delay) + timing_radius',
                  '8 * in.sps + (fit ? 31 : std::abs(delay)) + timing_radius')
    predict = s[s.index('    auto predict=',start):s.index('    if(best.second!=initial)',start)]
    helper = '''
inline double fit603(const WalshInput& in, long block, double timing, int delay,
                     const ConvCode& code,int increment,uint64_t w,uint64_t other,bool fit,int guard_lag=0){
    '''+body+predict+'''
    if(fit)return score(w);
    return predict(w,0)-predict(other,0);
}
'''
    helper = change(helper, 'fit ? 31 : std::abs(delay)',
                    'fit ? 31 : (guard_lag ? guard_lag : std::abs(delay))')
    s = s[:start]+helper+s[start:]
    key = '            double cv=predict(best.second,0)-predict(initial,0);'
    s = change(s,key,key+r'''
            std::fprintf(stderr,"Test603 %ld %d %a",block,delay,cv);
            for(int lag=-31;lag<=31;lag++) if(std::abs(lag)>=8)
                std::fprintf(stderr," %a",fit603(in,block,timing,lag,code,increment,best.second,initial,false));
            std::fputc('\n',stderr);
''')
    if cross:
        s = change(s,key,key+r'''
            if(block==5568 && delay==-27){
                for(int g : {11,16,27}) for(int l : {-27,-16,-11,11,16,27})
                    std::fprintf(stderr,"Cross603 %d %d %a\n",g,l,
                            fit603(in,block,timing,l,code,increment,best.second,initial,false,g));
            }
''')
    key = '        // Deep fades can leave a valid Short block boundary'
    f.write_text(change(s,key,r'''
        if(use_predict && nsym==40 && bq>=0.32 && v==refined){
            uint64_t w=0;
            for(int i=0;i<40;i++) w |= uint64_t(v[i])<<i;
            long block=pos-nsym*kWalshLen;
            std::fprintf(stderr,"Fit603 %ld",block);
            for(int lag=-31;lag<=31;lag++) if(std::abs(lag)>=8)
                std::fprintf(stderr," %a",fit603(in,block,recovery_timing,lag,code,ip->increment,w,0,true));
            std::fputc('\n',stderr);
        }
'''+key))
    subprocess.run(['g++','-std=c++17','-O2','-pthread','-static','-s','-ffp-contract=off',
                    '-Wl,--build-id=none','-I'+str(d),'-DM110D_WALSH_FING_THR=2.0',
                    d/'bench.cpp','-o',d/'probe'],check=True)


LAGS = [x for x in range(-31,32) if abs(x)>=8]


def choose(fits,block,direction=0):
    assert block not in fits
    near = sorted(fits,key=lambda p:(abs(p-block),p))[:2]
    if len(near)<2:
        return near,None
    lags = [x for x in LAGS if not direction or x*direction>0]
    sums = [sum(fits[p][lag] for p in near) for lag in lags]
    return near,lags[sums.index(max(sums))] if sums.count(max(sums))==1 else None


DISCOVERY = (4802289, 4806902, 4909383)
# First two disjoint single-proposal repairs per architecture in sign603.
CONTROLS = (4800165, 4800201, 4900038, 4900074)


# Lowest two bit counts and shortest two endpoints per architecture among
# the other primary WEE single vetoes. Tie break by the other metric then ID.
EDGE = (4801301,4806489,4804261,4801094,4901529,4903103,4904718,4904518)


def check(root,d,seeds=DISCOVERY+CONTROLS+EDGE):
    files = image(root,MANIFEST)
    if not d.exists():
        build(d)
    seen = set()
    for order,arch in enumerate(('arm64','x86_64'),1):
        for i in range(648):
            for row in json.loads(files[f'39-{arch}/results/batch-{i:04d}.json'])[2]:
                if row[0][0] not in seeds:
                    continue
                seed = row[0][0]
                assert seed not in seen and order == (1 if seed < 4900000 else 2)
                seen.add(seed)
                if seed in CONTROLS+EDGE:
                    assert score(row)=='WEE' and row[2][1][6:8]==[1,1]
                with TemporaryDirectory() as tmp:
                    _,pair,log = run(row[0],order,Path(tmp)/'wave',exe=d/'probe')
                assert pair==reduced(row)
                (d/str(seed)).write_text('\n'.join(l for l in log if l.startswith(('Fit603 ','Test603 '))))
                report(seed,d)
    assert seen==set(seeds)


def parse(seed,d):
    fits,tests = {},{}
    for line in (d/str(seed)).read_text().splitlines():
        kind,p,*v = line.split()
        vals = dict(zip(LAGS,map(float.fromhex,v[-48:]),strict=True))
        assert kind in ('Fit603','Test603') and len(v)==(48 if kind=='Fit603' else 50)
        assert all(map(math.isfinite,vals.values()))
        assert int(p) not in fits and int(p) not in tests
        if kind=='Fit603':
            fits[int(p)] = vals
        else:
            native,cv = int(v[0]),float.fromhex(v[1])
            assert vals[native]==cv and cv<=0
            tests[int(p)] = (native,cv,vals)
    assert len(tests)==(2 if seed==4802289 else 1) and fits.keys().isdisjoint(tests)
    return fits,tests


def report(seed,d):
    fits,tests = parse(seed,d)
    for p,(native,cv,vals) in tests.items():
        near,lag = choose(fits,p)
        print(seed,p,native,cv,'neighbors',[(x-p)//1280 for x in near],
              'lag',lag,'margin',vals.get(lag),flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    root,d = map(Path,sys.argv[1:])
    if d.exists():
        raise FileExistsError(d)
    check(root,d)
