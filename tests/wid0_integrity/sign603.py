# SPDX-License-Identifier: GPL-3.0-or-later
"""Falsify three-offset consensus on single-proposal recoveries. No new policy."""
from pathlib import Path
import json
import sys
from tempfile import TemporaryDirectory

from draw603 import reduced
from flat_receipts import MANIFEST, image
from order523 import run
from pool_worker import score


def test(root, tail=False):
    data = image(root, MANIFEST)
    for order, suffix in enumerate(('arm64', 'x86_64'), 1):
        rows = [r for i in range(648)
                for r in json.loads(data[f'39-{suffix}/results/batch-{i:04d}.json'])[2]]
        # Discovery uses the first two. Check a disjoint subset from the opposite end.
        cases = [r for r in rows if score(r) == 'WEE' and r[2][1][6:8] == [1, 1]
                 and r[0][0] >= (4800000 if order == 1 else 4900016)]
        assert len(cases) >= 6
        cases = cases[-1:-5:-1] if tail else cases[:2]
        assert len(cases) == (4 if tail else 2)
        for row in cases:
            with TemporaryDirectory() as d:
                _, replica, log = run(row[0], order, Path(d)/'wave')
            assert replica == reduced(row)
            event, = [x for x in log if x.startswith('edit ')]
            delta = list(map(float, event.split()[-3:]))
            print(row[0][0], delta)
            assert delta[1] <= 0
            if max(delta) > 0:
                print('Stop. Requiring unanimity would sacrifice a verified recovery.')
                return
    print('No counterexample on selected repairs. No acceptance inference.')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    test(Path(sys.argv[1]), sys.argv[2:] == ['tail'])
