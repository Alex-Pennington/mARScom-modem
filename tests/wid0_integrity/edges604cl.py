# SPDX-License-Identifier: GPL-3.0-or-later
"""Post-decision boundary sensitivity. Never insert known bits into delivery."""
from spans604cl import np, sys, Path, span, contributions, ranks


def place(labels, start, host, width=18):
    shift = (start+np.arange(width)) % 40
    mask = int((1 << shift).sum())
    values = (((labels[:, None] >> np.arange(width)) & 1) << shift).sum(1)
    return (int(host) & ~mask) | values


def edges(words, t, soft, s):
    labels = np.unique(span(words, s, 18))
    i = np.flatnonzero(labels == span(t, s, 18))
    if not len(i):
        return [0]*5
    idx, = i
    out = []
    for host in (t, words[0]):
        batch = place(labels, s, host)
        assert batch[idx] == t or host != t
        c = contributions(batch, soft)[:, (s+np.arange(24)) % 40]
        for sl in ([slice(6, 18), slice(0, 18), slice(6, 24), slice(None)]
                   if not out else [slice(None)]):
            q = c[:, sl].sum(1)
            out.append(int((q >= q[idx]).sum()))
    assert out[0] == ranks(words, t, contributions(words, soft), s)[1]
    return out


def report(d):
    for seed, j in [(29126417, 0), (30126424, 3), (30126424, 4), (30126424, 8)]:
        for arm in (0, 1):
            with np.load(d/f'cl-{seed}-{arm}-{j}.npz') as a:
                w, t, soft = a['ranked'], int(a['target']), a['soft']
            r = np.array([edges(w, t, soft, s) for s in range(40)])
            print(seed, j, arm, 'start16', r[16].tolist(), 'top24', ((r > 0) & (r <= 24)).sum(0).tolist(),
                  'first', (r == 1).sum(0).tolist())


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]).resolve())
