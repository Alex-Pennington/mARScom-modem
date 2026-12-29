"""Blind held-out challenge to the frozen 731 selector. Synthetic scratch only."""
from pathlib import Path
import json
import sys

import shadow719 as observer
from lower725 import records
from switch731 import audit, points

CASES = [('clean' if k % 2 else 'noise', 7320100+k) for k in range(1, 5)]
DIPS = {'40': (18316, .40), '35': (18316, .35), '30': (18316, .30),
        'early': (17916, .30), 'late': (18716, .30), '00': (18316, 0.)}
LABELS = ('full', 'low', 'short', *DIPS)


def observe(repo, job):
    base = observer.obs.base
    observer.CASES, observer.LABELS = CASES, LABELS
    before = """    elif label.isdigit():
        floor = int(label)/100"""
    after = f"""    elif label in {tuple(DIPS)!r}:
        turn, floor = {DIPS!r}[label]
        assert turn+2400 < 22860"""
    base.DRIVER = base.replace_once(base.DRIVER, before, after)
    observer.observe(repo, job)


def check(repo, path):
    q = points(repo)
    rows = [json.loads(line) for line in path.read_text().splitlines()]
    for label in LABELS:
        events = [r['whole'] for r in rows if r['label'] == label]
        assert len(events) == len(CASES)
        print(label, 'native bits', [e['errors'] for e in events],
              'clean wrong', sum(e['clean'] and not e['exact'] for e in events))
    totals = audit(q, records(q, path, CASES, LABELS))
    for (group, name), stats in totals.items():
        assert stats['n'] == (4 if group == 'zero' else 32)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    mode, repo, other = sys.argv[1:]
    {'observe': observe, 'check': check}[mode](Path(repo).resolve(), Path(other).resolve())
