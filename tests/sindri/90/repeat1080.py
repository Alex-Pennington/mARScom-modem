# SPDX-License-Identifier: GPL-3.0-or-later
"""Separate contribution of each repetition from aggregate clipping."""
from end1079 import Path,sys,Random,np,pinned,donors,pair,common,errors
from cost1072 import encode,unpacked,gaps


def contributions(rows,sign):
    v = rows[:len(sign)].astype(np.int64)
    parts = sign@v
    raw = v.sum(axis=1)
    clipped = np.clip(raw,-127,127)
    return parts.tolist(),int(sign@(clipped-raw)),int(sign@clipped)


def report(folder):
    data = pinned(folder,'10500102-0')
    truth = Random(10500102).randbytes(240)
    terminal = {name:(cols,pair(rows)[1]) for name,cols,rows in donors(data)}
    rival, = common(terminal)-{truth}
    assert truth in common(terminal) and errors(truth,rival)==7
    a,b = [np.fromiter(encode(unpacked(w)),dtype=np.int64) for w in (truth,rival)]
    sign = 2*(b-a)
    print('different coded positions',np.count_nonzero(sign))
    for name,rows in zip(('stock','half','quarter'),data,strict=True):
        parts,adjust,total = contributions(rows,sign)
        assert sum(parts)+adjust==total==sum(gaps(truth,rival,rows))
        print(name,parts,adjust,total,'output errors',
              [errors(truth,w) for w in pair(rows)])


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
