# SPDX-License-Identifier: GPL-3.0-or-later
"""Post-decision audit on a missed word. No truth in blind528 or its traces."""
from blind528 import audit525, work, read, passes, projected_list, profile, np, unpack
from payload_audit import fixture
from admit527 import gainfit, trend
from missing520 import count
from trend526 import templates


def projection(z):
    index = (np.arange(z.y.shape[1]) + z.start) // 64
    g = trend(gainfit(z, z.y[1])[None])[0]
    X = z.bank[:, :, 0] * g[index]
    m = X.mean(axis=1, keepdims=True)
    d = X-m
    y = z.y[1]-m.sum(0)
    q = (2*(d.conj()*y).real - abs(d)**2).sum(axis=2)
    a, b, c, e = q.T
    soft = np.stack([np.maximum(a,b)-np.maximum(c,e), np.maximum(a,c)-np.maximum(b,e)],axis=1)
    return soft.ravel(), g[index]


def audit(seed, i, errors):
    audit525.root = work
    z = read(seed, i)
    assert z.truth == -1
    ref = np.roll(unpack(fixture(seed)).astype(int)[40*i:40*i+40], -6)
    truth = int(ref @ (1 << np.arange(40)))
    assert (truth ^ z.initial).bit_count() == errors
    first, second = passes(z)
    extra, _ = projected_list(z)
    soft, g = projection(z)
    rows = audit525.generated(soft.reshape(40,2))[0]
    np.testing.assert_array_equal(rows @ (1 << np.arange(40)), extra)
    ranks = [count(ref, s) for s in [*z.soft, soft]]
    for rank, group in zip(ranks, (first,second,extra)):
        assert (truth in group) == (rank <= 24)
    words = np.unique(np.r_[first,second,extra,truth])
    print('within state', ranks, 'forced union size', len(words))
    pos = int(np.searchsorted(words, truth))
    base = int(np.searchsorted(words, z.initial))

    def report(name, scores):
        win = scores.argmax()
        print(name, 'truth rank', 1+int((scores>scores[pos]+1e-9).sum()),
              'winner errors', (int(words[win])^truth).bit_count(),
              'truth vs stock and winner', np.round(scores[pos]-scores[[base,win]], 5))

    original = profile(z,words,z.y)
    for k,score in enumerate(original):
        report('quadratic '+str(k-1),score)
    # Estimate the gain from samples invariant to Walsh choices.
    # Contrast with an independent polynomial fitted to each candidate.
    t = (np.arange(len(g))+z.start+.5)/1280-1
    free = []
    common = []
    for j in range(0,len(words),128):
        X = templates(z,words[j:j+128])
        common.append((2*(X.conj()*(z.y[1]*g.conj())).real-abs(X*g)**2).sum(1))
        for_degree = []
        for n in [1,2,3,4]:
            V = np.vander(t, n, increasing=True)
            gram = (abs(X)**2 @ (V[:,:,None]*V[:,None,:]).reshape(len(V),-1)).reshape(-1,n,n)
            b = (X.conj()*z.y[1]) @ V
            c = np.linalg.solve(gram,b[...,None])[...,0]
            for_degree.append((b.conj()*c).sum(1).real)
        free.append(for_degree)
    table = np.concatenate(free,axis=1)
    np.testing.assert_allclose(table[2],original[1],rtol=1e-10)
    for n, scores in enumerate(table):
        report('degree '+str(n),scores)
    report('common',np.concatenate(common))


if __name__ == '__main__':
    audit(5281203,6,20)
