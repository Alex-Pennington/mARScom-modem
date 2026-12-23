# SPDX-License-Identifier: GPL-3.0-or-later
"""Trace new stock errors with shadow scores only. Reuse checkshared479.
Reject the comparison if the count retry could trigger or if any recorded
receiver decision or output byte changes. Test two exact controls too."""
from lock479 import fixture,ThreadPoolExecutor,os,subprocess,json

def test(t):
    seed,fade,n,snr=t
    def arm(shadow):
        env={k:v for k,v in os.environ.items() if not k.endswith('479')}
        env.update(FADE479=str(fade),NOISE479=str(n))
        if shadow:env.update(COUNT479='1',SHADOW479='1')
        p=subprocess.run(['checkshared479/probe',str(seed),'short',str(snr),'-75','-20','.5','-6',
                          '300','2700','single','0'],env=env,capture_output=True,text=True,check=True,timeout=180)
        ref,data=p.stdout.splitlines()
        assert ref==fixture(seed)
        a=data.split()
        lines=p.stderr.splitlines()
        assert not any(l.startswith('phase ') and l.split()[1]!='17' and l.split()[2]=='17' for l in lines)
        return a[:6]+a[-1:],[l for l in lines if l.startswith(('read ','word ','phase ','exit '))],lines
    a=arm(False)
    b=arm(True)
    assert a[:2]==b[:2]
    return [t,a[0][1:6],[l for l in b[2] if l.startswith(('word ','confirm ','agreement ','union ','phase '))]]

if __name__=='__main__':
    jobs=[(4796532,4791001,n,-1) for n in (4798002,4798004)]+[(s,s,s,-3) for s in (4798101,4798103)]
    with ThreadPoolExecutor(2) as pool:
        for row in pool.map(test,jobs):print(json.dumps(row),flush=True)
