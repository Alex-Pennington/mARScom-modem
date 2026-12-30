# SPDX-License-Identifier: GPL-3.0-or-later
"""Check fixed word pairs on disjoint short paths with long-path controls."""
from hashlib import sha256
from pathlib import Path
import sys

from fourth604dj import audit, cells, CALLS


def key(row):
    return sha256(f'604dk-{row[0][0]}'.encode('ascii')).digest()


def select(groups):
    prior, chosen = set(CALLS) | {32126442}, []
    for order, level, label, group in groups:
        prior.update(r[0][0] for r in group[:4])
        spacing = {'WWW': 0.5, 'EEE': 2}[label]
        pool = [r for r in group[4:] if r[0][4] == spacing]
        if pool:
            chosen.append((order, min(pool, key=key)))
    ids = {r[0][0] for _, r in chosen}
    assert len(ids) == len(chosen) and ids.isdisjoint(prior)
    return chosen


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    root, d = (Path(x).resolve() for x in sys.argv[1:])
    roster = select(cells(root))
    assert len(roster) == 5
    print([(order, r[0][0], r[0][4]) for order, r in roster], flush=True)
    for order, record in roster:
        audit(d, order, record)
