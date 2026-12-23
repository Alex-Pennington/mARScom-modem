# SPDX-License-Identifier: GPL-3.0-or-later
"""Frozen paired transfer check after defer479.build(). No rule changes.
Separate payload transfer, fresh noise and independent propagation groups."""
from defer479 import fixture,test,ThreadPoolExecutor,json

if __name__=='__main__':
    seeds=[s for s in range(4798201,4799600) if len(fixture(s))==90][:3]
    assert len({fixture(s)[60:70] for s in [4796532,*seeds]})==4
    jobs=[(s,4791001,n,'single',-1) for s in seeds for n in (4798002,4798004)]
    jobs.extend((seeds[0],4791001,n,'single',-1) for n in range(4799601,4799605))
    jobs.extend((s,s,s,m,-3) for s in range(4799701,4799704) for m in ('single','dual','null'))
    with ThreadPoolExecutor(3) as pool:
        for row in pool.map(test,jobs):print(json.dumps(row),flush=True)
