# SPDX-License-Identifier: GPL-3.0-or-later
"""4660100 is diagnosis only. Frozen prior triple protection, disjoint
467 range. Require two distinct gains and no exact losses or new wrongs."""
from protect_path import build,pair,concurrent,json,Counter
if __name__=='__main__':
    build()
    assert pair((4660100,8,-75,-20))=='WE'
    with concurrent.futures.ThreadPoolExecutor(5) as pool,open('protect_high.jsonl','x') as f:
        for snr,n in [(8,48),(-3,16)]:
            jobs=[(i,snr,k*75,k*20) for i in range(4670001,4670001+n) for k in (1,-1)]
            counts=Counter()
            for job,out in zip(jobs,pool.map(pair,jobs)):
                print(json.dumps([*job,out]),file=f,flush=True)
                counts[out]+=1
            print(snr,counts,flush=True)
