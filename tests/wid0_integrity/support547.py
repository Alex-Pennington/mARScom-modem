# SPDX-License-Identifier: GPL-3.0-or-later
"""Compare proposal support before any possible reselection.
The eight frozen lists remain separate from additional experimental words.
Keep original input families and eligibility. No change to any decoder.
"""
from time import process_time
from history547 import estimate, rotate, previous, predict, np
from projection547 import pairs, prepare, models, replay, generate, sample, reference, paths
from freeze543 import proposals, copy
from list514 import digits
from bitrisk546 import bits, marginals
from scan544 import eligibility, root, json
from nested544 import select


def closed(q):
    words, d, score = paths(q, 2)
    pool = words @ (1 << np.arange(40))
    totals = q[np.arange(40),d].sum(1)
    return pool, int(pool[score.argmax()]), int(pool[totals.argmax()])


def archive(p):
    bank = list(models(p))
    z,y,f = bank[0]
    f2 = estimate(p,z,f)
    if f2 is None:
        return None
    old = y/p.z.y[1]
    rot = rotate(z,old,f,f2)
    prior = previous(p,z,f2)
    return bank,old,f2,rot,prior


def additions(history, grid):
    bank,_,f2,rot,prior = history
    return [closed(predict(z,grid[j]*rot,f2,prior)[0])
            for j,(z,_,_) in zip((1,0,2),bank)]


def baseline(p, history, grid):
    bank,old,_,_,_ = history
    return proposals(p.z,[copy(bank[j][0]) for j in [1,0,2]],old,grid,True)


def classify(p, history, grid, audit=False):
    truth = reference(p.seed,p.block)
    existing = baseline(p,history,grid)
    new = additions(history,grid)
    combined = [row[0] for row in new]
    support = [int(truth in w) for w in existing+combined]
    errors = [[int(w^truth).bit_count() for w in row[1:]] for row in new]
    print('coverage',support,'max-log and digit errors',errors,flush=True)
    if audit:
        z = copy(history[0][0][0])
        z.y = grid*history[3]
        union = np.unique(np.concatenate(existing+combined))
        # Test the stronger claim that even a selector supplied all these
        # proposals would retain the word under original family support.
        pick,stage = select(z,existing,union,history[2])
        print('union',len(union), stage,None if pick is None else
              int(pick^truth).bit_count(),flush=True)
    return bool(sum(support[:8])),bool(sum(support[8:]))


def check():
    prepare()
    for p in pairs():
        if not p.delivered:
            continue
        history = archive(p)
        original = json.loads((root/str(p.seed)/'receiver').read_text())[4][0]
        print(p.seed,eligibility(p.seed,original),flush=True)
        if history is None:
            print('history unavailable')
            continue
        bank,_,f2,rot,prior = history
        signs = []
        for j,(z,_,_) in zip((1,0,2),bank):
            row = []
            for side in (0,1):
                q,_ = predict(z,p.z.y[j]*rot,f2,prior,side=side)
                lead = (bits(p.before)-bits(p.after)) @ (1-2*marginals(q))
                row.append(float(lead))
            signs.append(row)
        print('expected bit difference',np.round(signs,4).tolist(),p.errors(),flush=True)
        if p.seed not in (5350501,5410501):
            continue
        draw = {5350501:5464002,5410501:5464003}[p.seed]
        _,_,sd,g,f,t = replay(p)
        noise = sd*10**.1*sample(generate([draw])[1][0],f,t)
        start = process_time()
        classify(p,history,g[0]+noise,True)
        print('CPU s',round(process_time()-start,3),flush=True)


if __name__=='__main__':
    check()
