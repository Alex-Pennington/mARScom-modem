# SPDX-License-Identifier: GPL-3.0-or-later
"""Conditional six-bit tail-biting state enumeration after a bypass search.
Keep the other 34 input bits fixed. Score each state on all timing grids."""
from bypass529 import dest, decode
from verify529 import metrics
from map529 import np, grid, read, root, word, unpack
from audit525 import matrix


def trial(seed,i):
    z = grid(seed,'stock',i)
    assert z.lag
    pairs = np.fromfile(dest/f'{seed}.{i}').reshape(-1,2)
    old, top = pairs[:2,0].astype(int)
    states = (top & ((1<<34)-1)) | (np.arange(64)<<34)
    X = np.stack([matrix(z,w) for w in states])
    time = np.arange(len(X[0]))+z.start
    y = z.y.T
    energy = (abs(y)**2).sum(0)
    loss = np.zeros((64,3))
    for j in range(40):
        left, right = 64*j,64*(j+1)
        test = (time>=left)&(time<right)
        train = (time>=left-128)&(time<right+128)&((time<left-z.guard)|(time>=right+z.guard))
        a = X[:,train]
        h = a.conj().transpose(0,2,1)
        coef = np.linalg.solve(h@a,h@y[train])
        loss += (abs(y[test]-X[:,test]@coef)**2).sum(1)
    value = -loss/energy
    original = int(top>>34)
    best = value.argmax(0)
    for k in set([*best,original]):
        np.testing.assert_allclose(value[k],metrics(z,states[k])[3:],atol=1e-10,rtol=0)
    # Score the reference only after all rankings.
    bits = unpack((root/str(seed)/'reference').read_text())[40*i:40*(i+1)]
    ref = word(bits)
    print(seed,i,'errors old, top',int(old^ref).bit_count(),int(top^ref).bit_count(),
          'ref included',ref in states,'unanimous',len(set(best))==1,
          'best errors',[int(w^ref).bit_count() for w in states[best]],
          'relative to top',np.round(1000*(value.max(0)-value[original]),4))
    if ref in states:
        print('ref ranks',1+(value>value[ref>>34]+1e-10).sum(0))
    print('top changes in output order',np.flatnonzero(decode(top)^bits))


if __name__=='__main__':
    for case in [(5290102,3),(5290101,1),(5290101,2),(5290103,2),
                 (5290602,1),(5290603,1),(5291106,1)]:
        trial(*case)
