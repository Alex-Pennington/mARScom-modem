# SPDX-License-Identifier: GPL-3.0-or-later
"""Do the two apparent gains over max-log also improve on the original
eight-list weighted selector? Keep the two original successes as controls.
Check both families and the identical extra-omission refits on the joint arm.
"""
from copy import copy
from null547 import audit
from digit547 import prepare, pairs, archive, replay, generate, sample, baseline, reference, np
from nested544 import select


def run():
    prepare()
    for p in pairs():
        if p.seed not in (5350501,5410501):
            continue
        hist = archive(p)
        bank,rot,_,_,_ = hist
        _,_,sd,g,f,t = replay(p)
        first = 5471001 if p.seed==5350501 else 5471003
        for draw,wave in enumerate(generate([first,first+1])[1],first):
            signal = g[0]+sd*10**.1*sample(wave,f,t)
            pools = baseline(p,hist,signal)
            z = copy(bank[0][0])
            z.y = signal*rot
            pick,stage = select(z,pools,np.unique(np.concatenate(pools)),bank[0][2])
            print(draw,stage,None if pick is None else
                  int(pick^reference(p.seed,p.block)).bit_count(),flush=True)
            audit(p,hist,signal,False)


if __name__=='__main__':
    run()
