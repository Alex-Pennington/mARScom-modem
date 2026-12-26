# SPDX-License-Identifier: GPL-3.0-or-later
"""Read-only attribution on original rows. No parser modification.
Require two complete agreeing payload neighbors for rotation. Evaluate
proposals separately from stock eligibility. Never use a partial tail.
"""
from paired543 import proposals, screen, copy, np, reference
from freeze543 import receiver, choose, shifted, times, root, sha256, json
from compact539 import block, fit, matrix


def audit(s,i):
    p = root/str(s)
    spec,_,_,sha,[stock] = json.loads((p/'receiver').read_text())
    assert sha==sha256((p/'audio').read_bytes()).hexdigest()
    assert all(stock[:3]) and stock[3]==4*len(stock[-1])
    rows = [block(s,j)[1] for j in range(stock[4])]
    disputed = [j for j,w in enumerate(rows) if len(set(w))>1]
    assert i in disputed
    if not block(s,i)[0][1]:
        return 'zero lag'
    if i<1 or 40*(i+2)>stock[3]:
        return 'boundary'
    if any(j in disputed for j in (i-1,i+1)):
        return 'neighbor'
    z,base,band,d,f = receiver(s,i)
    hz = choose(s,i,band,d,f)
    if hz is None:
        return 'frequency'
    rot = np.exp(-2j*np.pi*hz*times(z)*1280/4800)
    models = [shifted(z,band,f,d,j-1) for j in range(3)]
    pools = proposals(z,models,rot,z.y,True)
    words = np.unique(np.concatenate(pools+[np.array(base)]))
    m = copy(models[1])
    m.y = z.y*rot
    pick,stage = screen(m,pools,words)
    if pick is None:
        return stage
    quality = lambda w:fit(z,matrix(z,w)).max()
    lead = min(quality(pick)-quality(w) for w in base if w!=pick)
    print('native lead',round(1000*lead,5),'word errors',int(pick^reference(s,i)).bit_count())
    if pick==base[-1]:
        return 'confirm'
    return 'native veto' if lead<=1e-10 else 'shadow change'


if __name__=='__main__':
    for s,i in [(5420505,10),(5390504,2),(5390504,3),(5351501,7),(5411503,5),(5410501,4)]:
        print(s,i,audit(s,i),flush=True)
