# SPDX-License-Identifier: GPL-3.0-or-later
"""Disjoint propagation controls for digit547. One draw per new fade,
paired at nominal and +2 dB noise with a null. Retain zero-lag abstention.
No fitting or changing rules from outcomes. Require a further stable gain
without a lost stable exact, stable error or stable noise word.
"""
from types import SimpleNamespace
from digit547 import prepare, archive, replay, generate, sample, test, process_time
from transfer546 import root, stock, json
from previous544 import passes

CONTROLS = [5370502,5390503,5411502,5411504]


def run():
    prepare()
    fades = set()
    for draw, seed in enumerate(CONTROLS,5472001):
        spec,_,_,_,[record] = json.loads((root/str(seed)/'receiver').read_text())
        assert record[2] and record[3] >= 240
        assert spec[0] not in fades | {5350095,5410149,5411137}
        fades.add(spec[0])
        z = stock.grid(seed,4,root,'stock')
        if not z.lag:
            print(seed,'zero lag, abstain',flush=True)
            continue
        _,before,after = passes(seed,4,root,'stock')
        p = SimpleNamespace(seed=seed,block=4,z=z,before=before,after=after)
        hist = archive(p)
        if hist is None:
            print(seed,'unavailable history',flush=True)
            continue
        _,_,sd,g,f,t = replay(p)
        noise = sd*sample(generate([draw])[1][0],f,t)
        start = process_time()
        for label,grid in [('nominal',g[0]+noise),('stress',g[0]+10**.1*noise),
                           ('null',10**.1*noise)]:
            print(seed,draw,label,flush=True)
            test(p,hist,grid,label=='null')
        print('CPU s',round(process_time()-start,3),flush=True)


if __name__=='__main__':
    run()
