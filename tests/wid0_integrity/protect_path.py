# SPDX-License-Identifier: GPL-3.0-or-later
"""Independent stock vs triple agreement protection. Stock candidate search only.
48 SHORT seeds 4630001..48 at -3 dB -75Hz/-20ppm, first 24 also receive two controls
(+75Hz/+20ppm at -3 dB, zero offset at +8 dB). Require two distinct gains,
no lost exact messages, new wrong deliveries or high-SNR degradation.
The previous 4620028 case is development only."""
from rescore import sub,Path,shutil,subprocess,json,concurrent
from collections import Counter

def build():
    root=Path('protect-build')
    shutil.copytree('scratch',root,dirs_exist_ok=True)
    h=root/'m110d/appd_walsh.h'
    h.write_text(sub(h.read_text(),'if (recovery_delay)\n                refined', '''if (recovery_delay && !(v == refined && walsh_closed_path(s1,s2,code)==refined))
                refined'''))
    subprocess.run(['g++','-O2','-std=c++17','-pthread','-Iprotect-build','-DM110D_WALSH_FING_THR=2.0',str(root/'bench.cpp'),'-o',str(root/'check')],check=True)

def pair(task):
    seed,snr,hz,ppm=task
    out=''
    for exe in ['scratch/b2','protect-build/check']:
        p=subprocess.run([exe,str(seed),'short',str(snr),str(hz),str(ppm)],capture_output=True,text=True,timeout=120,check=True)
        truth,info,got=p.stdout.splitlines()
        acq,ident,eom,end,count=map(int,info.split())
        if not out:reference=truth,acq,ident
        if (truth,acq,ident)!=reference:raise ValueError(task)
        out+='M' if not eom else 'E' if ident and end==4*len(truth) and got==truth else 'W'
    return out
if __name__=='__main__':
    build()
    dev=pair((4620028,-3,-75,-20))
    print('development',dev,flush=True)
    if dev!='WE':raise ValueError('mechanism not reproduced')
    with concurrent.futures.ThreadPoolExecutor(6) as pool,open('protect.jsonl','x') as f:
        for snr,hz,ppm,n in [(-3,-75,-20,48),(-3,75,20,24),(8,0,0,24)]:
            tasks=[(i,snr,hz,ppm) for i in range(4630001,4630001+n)]
            results=list(pool.map(pair,tasks))
            for task,r in zip(tasks,results):print(json.dumps([*task,r]),file=f,flush=True)
            print(snr,hz,ppm,Counter(results),flush=True)
