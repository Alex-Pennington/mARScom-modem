# SPDX-License-Identifier: GPL-3.0-or-later
"""Run from generation directory after generate.py --panel, before removing scratch/."""
import json
import shutil
import subprocess
from pathlib import Path
from audit import rotate, diff

root=Path('trace-build')
root.mkdir(exist_ok=True)
shutil.copytree('scratch/m110d',root/'m110d',dirs_exist_ok=True)
header=root/'m110d/appd_walsh.h'
s=header.read_text()
for marker,expr,tag in [
    ('// Use the first codeword as training','ip->input_bits==40 ? walsh_closed_path(s1,s2,code) : v','C'),
    ('// Deep fades can leave','viterbi_tb(s1,s2,code)','T'),
    ('// Deep fades can leave','refined','R')]:
    if s.count(marker)!=1: raise ValueError(marker)
    s=s.replace(marker,'''{ std::fprintf(stderr,"'''+tag+'''");
    for (int x: ('''+expr+''')) std::fprintf(stderr,"%d",x);
    std::fprintf(stderr,"\\n"); }
    '''+marker)
header.write_text(s)
subprocess.run(['g++','-O2','-std=c++17','-pthread','-Itrace-build','-Iscratch',
                '-DM110D_WALSH_FING_THR=2.0','scratch/bench.cpp','-o','trace-build/check'],check=True)
for p in sorted(Path('inputs').glob('*.json')):
    r=json.loads(p.read_text())
    arm=r['arms'][1]
    if not arm['native']['eom'] or arm['native']['decoded']==r['truth']: continue
    cmd=['trace-build/check']+[str(r[k]) for k in ('seed','mode','snr','hz','ppm')]
    run=subprocess.run(cmd,capture_output=True,text=True,check=True,timeout=120)
    truth,info,decoded=run.stdout.splitlines()
    if truth!=r['truth'] or decoded!=arm['native']['decoded']: raise ValueError(p)
    bits=''.join(format(x,'08b') for x in bytes.fromhex(truth))
    lines=run.stderr.splitlines()
    for i,(soft,initial,final) in enumerate(arm['blocks']):
        b,v,c,t,mid,f=lines[6*i:6*i+6]
        if (b,v,f)!=('B '+soft,'V'+initial,'F'+final): raise ValueError(p)
        ref=bits[i*len(initial):(i+1)*len(initial)]
        errors=[len(diff(rotate(z[1:]),ref)) for z in (v,c,t,mid,f)]
        if errors[-1]: print(p.stem,i,errors,flush=True)
