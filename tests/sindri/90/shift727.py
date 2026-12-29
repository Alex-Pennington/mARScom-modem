"""Fresh C12800US controls and shifted 50 ms dips using the 719 observer."""
from pathlib import Path
import sys

import shadow719 as observer

CASES = [('clean' if k % 2 else 'noise', 7270100+k) for k in range(1, 5)]
LABELS = ('full', 'low', 'short', '40', '30', 'early', 'late')


def run(repo, job):
    base = observer.obs.base
    observer.CASES, observer.LABELS = CASES, LABELS
    before = """    elif label.isdigit():
        floor = int(label)/100"""
    after = """    elif label in ('40', '30', 'early', 'late'):
        turn = 18316 + {'early': -400, 'late': 400}.get(label, 0)
        assert turn+2400 < 22860
        assert (label, turn) in (('40',18316),('30',18316),('early',17916),('late',18716))
        floor = .40 if label == '40' else .30"""
    base.DRIVER = base.replace_once(base.DRIVER, before, after)
    # The driver checks identical input outside the specified dip, distinct PCM,
    # the file/stream pair, and parity with the uninstrumented receiver.
    observer.observe(repo, job)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run(*(Path(s).resolve() for s in sys.argv[1:]))
