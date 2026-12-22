# SPDX-License-Identifier: GPL-3.0-or-later
"""Native spot checks per primary cell. Reverse order on every class change."""
from predictive_panel import *
def build_native():
    s=Path('scratch/bench.cpp').read_text()
    s=sub(s,'argc!=6','argc!=10')
    s=sub(s,'{1,0,0.5,0}', '{atof(argv[6]),atof(argv[7]),0.5,0}')
    s=sub(s,'cfg.bp_lo_hz=300; cfg.bp_hi_hz=2700;', 'cfg.bp_lo_hz=atof(argv[8]); cfg.bp_hi_hz=atof(argv[9]);')
    Path('native_check.cpp').write_text(s)
    subprocess.run(['g++','-O2','-std=c++17','-pthread','-Iscratch','-DM110D_WALSH_FING_THR=2.0','native_check.cpp','-o','native_check'],check=True)
def native(t):
    p=subprocess.run(['./native_check',str(t[0]),'short',*map(str,t[1:8])],capture_output=True,text=True,check=True,timeout=180)
    truth,meta,got=p.stdout.splitlines()
    return [list(map(int,meta.split())),got]
def spot():
    build_native()
    with concurrent.futures.ThreadPoolExecutor(2) as pool:
        tasks=list(jobs())[:864:32]
        Path('primary-native.json').write_text(json.dumps(list(pool.map(native,tasks))))
def verify():
    rows=list(map(json.loads,open('predictive.jsonl')))
    assert [t for t,_ in rows]==list(jobs())
    refs=json.loads(Path('primary-native.json').read_text())
    assert len(refs)==27
    for (_, (a,b)),ref in zip(rows[:864:32],refs):
        assert [a[1:6],a[-1]]==ref
    for t,(a,b) in rows:
        if a[0]!=b[0]:
            _,(x,y)=run(t[:-1]+[t[-1][::-1]])
            for v,w in [(x,a),(y,b)]:assert v[:9]==w[:9] and v[-1]==w[-1]
            print(t,a[:9],b[:9],flush=True)
if __name__=='__main__':spot();verify()
