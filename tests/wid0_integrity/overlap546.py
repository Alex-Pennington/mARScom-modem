# SPDX-License-Identifier: GPL-3.0-or-later
"""One further stress draw and paired null per delivered lock.
No selection between raw and weighted. Audit whether a stable exact pick
is even missing in the earlier width-two proposal union.
"""
from deletion546 import pairs, models, replay, prepare, generate, sample, audit, reference, np
from freeze543 import proposals


def run():
    prepare()
    seeds = [4806902,5350501,5410501,5411503,5420505]
    for p in pairs():
        if not p.delivered:
            continue
        bank = list(models(p))
        _,_,sd,g,f,t = replay(p)
        seed = 5464001+seeds.index(p.seed)
        null = sd*sample(generate([seed])[1][0],f,t)*10**.1
        rot = bank[0][1]/p.z.y[1]
        for label,grid in (('stress',g[0]+null),('null',null)):
            out = list(audit(p,bank,grid))
            accepted = [None if r is None or r[1] else int(r[0]@(1<<np.arange(40))) for r in out]
            if label=='null':
                print(seed,label,'stable',[v is not None for v in accepted],flush=True)
                continue
            pools = proposals(p.z,[bank[j][0] for j in [1,0,2]],rot,grid,True)
            truth = reference(p.seed,p.block)
            print(seed,label,'reference present',any(truth in w for w in pools),
                  'stable errors',[None if v is None else int(v^truth).bit_count() for v in accepted],
                  'timing-only errors',[None if r is None else
                  int(int(r[0]@(1<<np.arange(40)))^truth).bit_count() for r in out],flush=True)


if __name__=='__main__':
    run()
