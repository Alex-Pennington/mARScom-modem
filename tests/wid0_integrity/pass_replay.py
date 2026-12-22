# SPDX-License-Identifier: GPL-3.0-or-later
"""Paired message counterfactual for the three observed agreements."""
from pass_probe import selected, sub, fixture, shutil, subprocess, Path
from pool_worker import score

def run():
    root=Path('pass-guard')
    shutil.copytree('predictive',root)
    h=root/'m110d/appd_walsh.h'
    h.write_text(sub(h.read_text(),'if (recovery_delay)','if (recovery_delay && v!=refined)'))
    subprocess.run(['g++','-O2','-std=c++17','-pthread','-Ipass-guard',
                    '-DM110D_WALSH_FING_THR=2.0',str(root/'bench.cpp'),'-o',str(root/'check')],check=True)
    for panel in (470,471):
        for t,meta,got in selected(panel):
            if t[0] not in (4700096,4700695,4710427):continue
            for exe in ['predictive/check','pass-guard/check']:
                r=subprocess.run([exe,str(t[0]),'short',*map(str,t[1:]),'01'],
                                 text=True,capture_output=True,check=True,timeout=180)
                truth,*lines=r.stdout.splitlines()
                assert truth==fixture(t[0])
                pair=[]
                for line in lines:
                    *f,data=line.split(' ')
                    pair.append([*map(int,f[1:]),data])
                if exe=='predictive/check':
                    assert pair[1][:8]==meta and (got is None or pair[1][-1]==got)
                print(t[0],exe,score([t,truth,pair]),[x[3] for x in pair],flush=True)
if __name__=='__main__':run()
