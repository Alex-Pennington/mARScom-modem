# SPDX-License-Identifier: GPL-3.0-or-later
"""Build the self-contained, synthetic 604ab comparison from a public checkout."""
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory


def replace(f,key,value):
    s = f.read_text()
    if s.count(key)!=1:
        raise ValueError(key)
    f.write_text(s.replace(key,value))


def build(dest):
    here = Path(__file__).resolve().parent
    with TemporaryDirectory() as tmp:
        d = Path(tmp)
        for folder in ('channel','m110d'):
            shutil.copytree(here.parents[1]/'third_party/m110-modem/src'/folder,d/folder)
        h = d/'m110d/appd_walsh.h'
        replace(h,'const cplx compensate = std::polar(1.0, -carrier_phase);',
                'const cplx compensate = flat604 && nsym==40 ? cplx(1,0) : std::polar(1.0,-carrier_phase);')
        f = d/'channel/appe_channel.h'
        replace(f,'cd cnormal() { return cd(normal(), normal()) * std::sqrt(0.5); }','''
    cd cnormal(){
        double a=normal();
        double b=normal();
        return (draw_order==1 ? cd(a,b) : cd(b,a))*std::sqrt(0.5);
    }''')
        replace(f,'        Rng rng(c.seed, 1);\n        for (auto& s : y) s += sd * rng.normal();','''
        Rng original(c.seed, 1), redraw(c.seed, 60410);
        const long begin=std::lround((payload604+9*5120)*(1.0+c.ppm*1e-6));
        const long end=begin+5120;
        for(long i=0;i<long(y.size());++i){
            const double a=original.normal(), b=redraw.normal();
            const int region=i<begin ? 1 : i<end ? 2 : 4;
            y[i] += sd*((mask604 & region) ? b : a);
        }''')
        shutil.copyfile(here/'paired604ab.cpp',d/'probe.cpp')
        subprocess.run(['g++','-std=c++17','-O2','-ffp-contract=off','-pthread',
                        '-DM110D_WALSH_FING_THR=2.0','-ffile-prefix-map='+str(d)+'=.',
                        '-I.','probe.cpp','-o',str(dest.resolve())],cwd=d,check=True)


if __name__=='__main__':
    build(Path(sys.argv[1]))
