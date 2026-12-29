# SPDX-License-Identifier: GPL-3.0-or-later
"""Exchange one transmit window of additive noise only, before filtering."""
from pathlib import Path
from tempfile import TemporaryDirectory
import shutil
import subprocess
import sys

from common604 import DEST, bits, change, run, score
from disjoint604e import cases, image, MANIFEST
from marker604d import MARK

NOISE = r'''        Rng original(c.seed, 1), redraw(c.seed, 60410);
        const long begin=std::lround((payload604+9*5120)*(1.0+c.ppm*1e-6));
        const long end=begin+5120;
        if(fs!=9600 || begin<0 || end>=long(y.size()) || c.ppm_per_s!=0) std::abort();
        std::fprintf(stderr,"Window604 %ld %ld\n",begin,end);
        for(long i=0;i<long(y.size());++i){
            const double a=original.normal(), b=redraw.normal();
            const int region=i<begin ? 1 : i<end ? 2 : 4;
            y[i] += sd*((mask604 & region) ? b : a);
        }'''


def build(d,noise=NOISE,instrument=None):
    shutil.copytree(DEST,d,ignore=shutil.ignore_patterns('probe','[0-9]*'))
    f = d/'bench.cpp'
    s = change(f.read_text(),'inline int draw_order;',
               'inline int draw_order, mask604; inline long payload604;')
    key = '    draw_order=std::stoi(argv[12]);'
    s = change(s,key,key+' mask604=draw_order/10; draw_order%=10;')
    key = '    std::vector<int> bits;'
    f.write_text(change(s,key,'    payload604=kSampleRate/5+chips.size()*sps;\n'+key))
    f = d/'channel/appe_channel.h'
    key = '        Rng rng(c.seed, 1);\n        for (auto& s : y) s += sd * rng.normal();'
    f.write_text(change(f.read_text(),key,noise))
    if instrument is not None:
        instrument(d)
    subprocess.run(['g++','-std=c++17','-O2','-pthread','-static','-s','-ffp-contract=off',
                    '-Wl,--build-id=none','-I'+str(d),'-DM110D_WALSH_FING_THR=2.0',
                    d/'bench.cpp','-o',d/'probe'],check=True)


def check(root):
    (order,row), = [(o,r) for o,r in cases(image(root,MANIFEST),3,1,3) if r[0][0]==4804433]
    t = row[0].copy()
    t[1] = 8
    want = bits(row[1])
    with TemporaryDirectory() as tmp:
        d = Path(tmp)
        build(d/'src')
        wave = d/'wave'
        def probe(mask):
            digest,trial,log = run(t,order+10*mask,wave,exe=d/'src/probe')
            assert (digest,trial)==run(t,order,wave,True)[:2]
            assert trial[1]==row[1]
            window, = [s for s in log if s.startswith('Window604 ')]
            words = [s.split() for s in log if s.startswith('W604 ')]
            def stream(k):
                return ''.join(w[k][-6:]+w[k][:-6] for w in words)
            first,second = stream(4),stream(5)
            a = trial[2][0]
            out = bits(a[-1])
            if a[2] and not a[5]:
                assert second[:a[3]]==out and second.find(MARK)==a[3]
            def errors(s):
                return [j for j,(x,y) in enumerate(zip(want,s)) if x!=y]
            print(mask,window,score(trial),a[2:6],len(errors(first)),len(errors(second)),
                  len(errors(out)),sorted({i//40 for i in errors(out)}),flush=True)
            return a
        old,new = probe(0),probe(7)
        assert old[-1]==row[1] and new[3]==old[3]==len(want)
        assert sum(x!=y for x,y in zip(want,bits(new[-1]),strict=True))==17
        local,other = probe(2),probe(5)
        print('local matches redraw',local==new,'rest matches original',other==old)
        if local!=new or other!=old:
            for mask in (1,4,3,6):
                a = probe(mask)
                print('original',a==old,'redraw',a==new)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    check(Path(sys.argv[1]))
