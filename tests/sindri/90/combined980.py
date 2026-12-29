"""Compare two unique horizon winners and unchanged emission at 979 triggers."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from split979 import cases, build, delta, read, select, verify
from joint976 import joint


def decide(v, early):
    last = -2
    for j in select(v, early):
        assert j > last+1
        last = j
        out = tuple(early[j:j+2])
        tables = joint(v, j)
        choices = [out] + [min(t, key=t.get) for t in tables]
        costs = [sum(t[p]-min(t.values()) for t in tables) for p in choices]
        best = costs.index(min(costs)) if costs.count(min(costs)) == 1 else 0
        yield j, choices, costs, best


def run(exe, *dirs):
    for folder, key in cases(*dirs):
        truth, v = read(folder, key)
        (early, _), = verify(exe, truth, [v], False)
        new = early.copy()
        for j, choices, costs, winner in decide(v, early):
            ref = tuple(truth[j:j+2])
            refid = choices.index(ref) if ref in choices else -1
            print(key, j, refid, *costs, winner)
            new[j:j+2] = choices[winner]
        old, changed = set(delta(early, truth)), set(delta(new, truth))
        print('total', key, len(old), len(changed), len(old-changed), len(changed-old))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(build(Path(sys.argv[1]).resolve(), Path(tmp)), *map(Path,sys.argv[2:]))
