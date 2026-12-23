# SPDX-License-Identifier: GPL-3.0-or-later
"""Conditional transfer only. Cross four changed draws with two disjoint
45-byte payloads on the original fade. Matched noise seed, not fixed power."""
from confirm479 import test,ThreadPoolExecutor,json
from lock479 import fixture

if __name__=='__main__':
    seeds=[s for s in range(4795401,4796401) if len(fixture(s))==90][:2]
    assert len({fixture(s)[60:70] for s in [4793058,*seeds]})==3
    jobs=[(n,s,4791001,'single',-1) for n in (4794008,4795009,4795012,4795206) for s in seeds]
    with ThreadPoolExecutor(3) as pool:
        for row in pool.map(test,jobs):print(json.dumps(row),flush=True)
