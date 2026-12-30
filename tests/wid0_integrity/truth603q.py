# SPDX-License-Identifier: GPL-3.0-or-later
"""Diagnostic only. Measure template rank after the native proposal is fixed."""
from pathlib import Path
import json
import math
import os
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

from neighbor603n import image, MANIFEST, reduced, score, run, change
from payload_audit import block_errors, fixture

SEEDS = (4907378,4900245,4907717,4903381)


def pack(payload,index):
    h = payload[10*index:10*(index+1)]
    assert len(h)==10
    return sum(int(b)<<((i-6)%40) for i,b in enumerate(f'{int(h,16):040b}'))


def build(d,instrument=None):
    shutil.copytree('order523',d,ignore=shutil.ignore_patterns('probe'))
    f = d/'m110d/appd_walsh.h'
    k = '            double cv=predict(best.second,0)-predict(initial,0);'
    f.write_text(change(f.read_text(),k,k+r'''
            {
                const auto truth = std::strtoull(std::getenv("DIAGNOSTIC603_WORD"),nullptr,10);
                int all=41, top=41;
                for(size_t i=0;i<ranked.size();++i){
                    int dist=__builtin_popcountll(truth^ranked[i].second);
                    all=std::min(all,dist);
                    if(i<shortlist) top=std::min(top,dist);
                }
                double f0=score(initial), f1=score(best.second), ft=score(truth);
                double p0=predict(initial,0), p1=predict(best.second,0), pt=predict(truth,0);
                if(f1!=best.first || p1-p0!=cv) std::abort();
                std::fprintf(stderr,"Truth603 %llu %llu %d %d %d %a %a %a %a %a %a\n",
                    (unsigned long long)initial,(unsigned long long)best.second,
                    delay,all,top,f0,f1,ft,p0,p1,pt);
            }
'''))
    if instrument:
        f.write_text(instrument(f.read_text()))
    subprocess.run(['g++','-std=c++17','-O2','-pthread','-static','-s','-ffp-contract=off',
                    '-Wl,--build-id=none','-I'+str(d),'-DM110D_WALSH_FING_THR=2.0',
                    d/'bench.cpp','-o',d/'probe'],check=True)


def check(root,d,instrument=None,analyze=None):
    files = image(root,MANIFEST)
    build(d,instrument)
    seen = set()
    for i in range(648):
        for row in json.loads(files[f'39-x86_64/results/batch-{i:04d}.json'])[2]:
            t,truth,(a,b) = row
            seed = t[0]
            if seed not in SEEDS:
                continue
            assert seed not in seen and truth==fixture(seed) and score(row)=='WWW'
            seen.add(seed)
            (index,old,new), = [(j,x,y) for j,(x,y,u,v) in
                                enumerate(block_errors(truth,a[-1],b[-1])) if u or v]
            word = pack(truth,index)
            with TemporaryDirectory() as tmp, patch.dict(os.environ,DIAGNOSTIC603_WORD=str(word)):
                _,pair,log = run(t,2,Path(tmp)/'wave',exe=d/'probe')
            assert pair==reduced(row)
            line, = [x for x in log if x.startswith('Truth603 ')]
            _,initial,best,delay,base,top,*metrics = line.split()
            assert int(initial)==pack(b[-1],index) and int(best)==pack(a[-1],index)
            assert (word^int(initial)).bit_count()==new and (word^int(best)).bit_count()==old
            f0,f1,ft,p0,p1,pt = map(float.fromhex,metrics)
            assert all(map(math.isfinite,(f0,f1,ft,p0,p1,pt))) and f1>=f0 and p1<=p0
            visited = int(base)==0 or int(top)<=2
            assert not visited or ft<=f1
            if analyze:
                analyze(seed,log,int(base),int(top))
            print(seed,index,delay,base,top,visited,ft-f1,pt-p0,ft-f0,pt-p1,flush=True)
    assert seen==set(SEEDS)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    check(*map(Path,sys.argv[1:]))
