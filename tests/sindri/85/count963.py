"""Score sign-only changes and immediate busy suppression from frozen traces."""
import json
from pathlib import Path
import sys
import tempfile

from busy959 import build, replay
from crop961 import peaks
from sign962 import summary, trace


def score(r):
    gates = [e.split() for e in r['events'] if e.startswith('GATE ')]
    spans = list(summary(r))
    assert len(gates) == len(spans)
    if not spans or not r['first_exact']:
        raise ValueError(('no exact predecessor', r['seed']))
    decisions = []
    for g, (start, used, frames, probes, bad) in zip(gates, spans):
        assert int(g[1]) == start and probes == frames and 0 < used <= probes
        mask = int(g[4])
        assert bool(mask & 32) == (10 * len(bad) > probes)
        kept = sum(t <= used for t in bad)
        new = (mask & ~32) | (32 if 10 * kept > used else 0)
        decisions.append((mask, new, kept, used))
    old, new = decisions[0][:2]
    assert (old == 0) == bool(r['first_clean'])
    exposed = False
    if old and not new and r['second_exact'] and r['second_clean']:
        # A clean predecessor skips any inside peak before either recovery path.
        (delta, metric), = peaks(r)
        det = next(e.split() for e in r['events'] if e.startswith('DET ')
                   and int(e.split()[1]) == delta + r['join'])
        if det[4:] == ['1', '0']:
            assert len(gates) == 2 and int(gates[1][1]) == r['second_start']
            assert int(gates[1][3]) == 0 and int(gates[1][4]) == 0
            assert 0.45 <= metric and int(det[1]) < int(det[3])
            exposed = True
    return r['seed'], r['arm'], decisions, exposed


if __name__ == '__main__':
    if len(sys.argv) == 1:
        with tempfile.TemporaryDirectory() as tmp:
            build(Path(tmp), instrument=trace)
            for r in replay(Path(tmp), 9630101, 27):
                print(json.dumps(r), flush=True)
    else:
        cases = set()
        for path in sys.argv[1:]:
            with open(path) as log:
                for line in log:
                    row = json.loads(line)
                    key = row['seed'], row['arm']
                    assert key not in cases
                    cases.add(key)
                    print(*score(row))
        assert cases == {(base + i, arm) for base in (9590101, 9600101, 9610101, 9630101)
                         for i in range(4) for arm in (-1, 0, 1)}
