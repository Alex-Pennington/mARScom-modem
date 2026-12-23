# SPDX-License-Identifier: GPL-3.0-or-later
"""Frozen small falsification after count479.build(). No change to a delivered
stock endpoint. Retry only missing cases with a parity-valid count-2 and
failed WID checksum whose count-aided estimate is 17. Triggered cases use
identical seeded audio. Any new wrong, exact loss or null accept rejects.
Require independent exact gain for further advancement. Report every case."""
from count479 import run,ThreadPoolExecutor,json,cases

def test(t):
    n,seed,fade,mode,snr=t
    def arm(env):
        return run(n,env,'count479/probe',seed,fade,mode,snr)
    a=arm({})
    phases=[list(map(int,l.split()[1:3])) for l in a[-1] if l.startswith('phase ')]
    # Do not preselect by the true WID or payload here. All missing cases
    # reaching a count fit get the second pass. Its C++ path checks checksum.
    retry=a[1]=='M' and bool(phases)
    b=arm({'COUNT479':'1'}) if retry else a
    return [t,a[1]+b[1],retry,phases[:1],b[2:5],
            [w.split()[1:] for w in b[-1] if w.startswith('word ') and int(w.split()[-1])]]

if __name__=='__main__':
    jobs=[(n,4793058,4791001,'single',-1) for n in cases if n not in (4794001,4794003)]
    jobs.extend((n,4793058,4791001,'single',-1) for n in range(4795001,4795013))
    jobs.extend((n,n,n,m,-3) for n in range(4795101,4795105) for m in ('single','dual','null'))
    with ThreadPoolExecutor(3) as pool:
        for r in pool.map(test,jobs):print(json.dumps(r),flush=True)
