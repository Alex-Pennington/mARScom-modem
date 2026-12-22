# SPDX-License-Identifier: GPL-3.0-or-later
"""Run after candidate_trace.py and fit_candidates.py, diagnostics only."""
from rescore import Path,shutil,subprocess,sub
import os,sys

def build():
    root=Path('fit-attribution')
    shutil.copytree('candidate-trace',root,dirs_exist_ok=True)
    h=root/'m110d/appd_walsh.h'
    src=Path('fit-build/m110d/appd_walsh.h').read_text()
    augmentation=src[src.index('// A separate list'):src.index('const uint64_t initial = pack(original);')]
    s=sub(h.read_text(),'int listed=0;',augmentation+'int listed=0;')
    s=sub(s,'constexpr int shortlist = 8;',src[src.index('if(std::getenv("FIT_LIST"))'):src.index('auto best = ranked.front();')])
    h.write_text(s)
    subprocess.run(['g++','-O2','-std=c++17','-pthread','-Ifit-attribution','-DM110D_WALSH_FING_THR=2.0',str(root/'bench.cpp'),'-o',str(root/'check')],check=True)

def inspect(seed,hz):
    args=[str(seed),'short','-3',str(hz),str(int(hz*20/75))]
    for fit in (False,True):
        env=os.environ.copy()
        env.pop('FIT_LIST',None)
        if fit:env['FIT_LIST']='1'
        def run(exe):
            return subprocess.run([exe,*args],capture_output=True,text=True,env=env,check=True,timeout=120)
        p=run('fit-attribution/check')
        if p.stdout!=run('fit-build/check' if fit else 'scratch/b2').stdout:raise ValueError('parity')
        for line in p.stderr.splitlines():
            if line.startswith('BLOCK'):block=line
            if line.startswith('SEARCH'):print(seed,fit,block,line,flush=True)
if __name__=='__main__':
    build()
    inspect(4610061,-75)
    inspect(4610029,75)
