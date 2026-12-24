# SPDX-License-Identifier: GPL-3.0-or-later
"""Keep receiver lock fixed and remove only the simulator's audio filter.
The raw comparison compensates the known integer pulse peak delay."""
from dataclasses import replace
from shutil import copytree
from tempfile import TemporaryDirectory
from unittest.mock import patch
import os
import numpy as np


from passband533 import Path, ROOT, read, evaluate, pulse, json
from trace529 import run, change
from prepare530 import compile_probe
from delay531 import dest as source

dest = Path('control533')


def build():
    dest.mkdir(mode=0o700)
    for directory in ('channel','m110d'):
        copytree(source/directory, dest/directory)
    app = (source/'bench.cpp').read_text()
    (dest/'bench.cpp').write_text('#include <vector>\ninline std::vector<double> raw533;\n'+app)
    channel = dest/'channel/appe_channel.h'
    key = '    run_biquads(audio_filter(c, fs), y);'
    channel.write_text(change(channel.read_text(),key,'    raw533=y;\n'+key))
    rx = dest/'m110d/appd_rx.h'
    key = '            for(long sf:recovery_frames_){'
    rx.write_text(change(rx.read_text(),key,r'''
            // The comparator uses exactly the locked frame positions and
            // oscillator, shifting only by the integer filter peak offset.
            auto raw=to_baseband(raw533,fs_,sps_);
            auto fp=std::fopen(std::getenv("RAW533"),"wbx");
            if(!fp)std::abort();
            int shift=std::stoi(std::getenv("SHIFT533"));
            for(long sf:recovery_frames_){
                for(int k=0;k<int(fixed_chips_.size())*sps_;++k){
                    double n=spos(sf+double(k)/sps_)-shift;
                    long i=long(n);
                    if(i<0 || i+1>=long(raw.size()))std::abort();
                    double f=n-i;
                    cplx v=raw[i]*(1-f)+raw[i+1]*f;
                    v*=std::polar(1.,-2*M_PI*fo_*n/fs_);
                    if(std::fwrite(&v,sizeof(v),1,fp)!=1)std::abort();
                }
            }
            if(std::fclose(fp))std::abort();
''' + key))
    compile_probe(dest)


def check(seed):
    p = ROOT/str(seed)
    t, order, noise, sha, [stock] = json.loads((p/'receiver').read_text())
    assert t[8]=='single'
    rec = read(seed)
    shift = pulse(rec.edges,rec.frequency)[1]-64
    with TemporaryDirectory(dir=dest) as tmp:
        path=Path(tmp)
        with patch.dict(os.environ,PAYLOAD524=str(seed),NOISE526=str(noise),SHIFT524='0',
                        PRE530=str(path/'pre'),TRACE529=str(path/'log'),
                        RAW533=str(path/'raw'),SHIFT533=str(shift)):
            digest,(_,_,[out]),_=run(t,order,path/'audio',False,dest/'probe')
        assert sha==digest and out==stock
        measured = read(seed,path/'pre')
        np.testing.assert_array_equal(rec.signal,measured.signal)
        raw = np.fromfile(path/'raw',complex).reshape(rec.signal.T.shape).T
        null = replace(rec, signal=raw, edges=None)
        result = evaluate(null)
        print(seed,'compensation',shift,'removed filter',flush=True)
        for arm in ['nominal','blind']:
            r=result[arm]
            print(arm,r['lags'],np.round(r['gain'],3),r['accepted'],r['choices'],flush=True)


if __name__=='__main__':
    if not (dest/'probe').exists():
        build()
    for s in [5310209,5302207,5270602]:
        check(s)
