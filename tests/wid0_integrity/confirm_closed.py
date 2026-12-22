# SPDX-License-Identifier: GPL-3.0-or-later
"""Independent SHORT confirmation. Primary stock vs arm 4, arm 1 descriptive only.
48 new clusters, four cells. Require exact gains on at least two distinct seeds,
no paired exact losses, no newly wrong reports and no +8 dB losses. No promotion.
Bootstrap all four cells together, paired by seed, 10000 draws, RNG 4590999."""
from path_panel import build,one,ThreadPoolExecutor,Counter,json
import random
if __name__=='__main__':
    build(False)
    delta=Counter()
    with ThreadPoolExecutor(5) as pool,open('closed_confirm.jsonl','x') as out:
        for cell in [(-3,75,20),(-3,-75,-20),(-3,0,0),(8,0,0)]:
            tasks=[(seed,*cell) for seed in range(4590001,4590049)]
            results=list(pool.map(one,tasks))
            for t,r in zip(tasks,results):
                print(json.dumps([*t,r]),file=out,flush=True)
                delta[t[0]]+=int(r[1]=='E')-int(r[0]=='E')
            print(cell,Counter(results),flush=True)
    rng=random.Random(4590999)
    samples=sorted(sum(rng.choices(list(delta.values()),k=48))*100/192 for _ in range(10000))
    print(sum(delta.values()),samples[249],samples[9749])
