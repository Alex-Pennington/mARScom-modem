"""Check 737 timing pairs and summarize detection separately from localization."""
from pathlib import Path
import sys

from noise737 import CASES


def audit(path):
    rows = [line.split() for line in path.read_text().splitlines()]
    expected = [(seed, 'late', 0) for seed in (7360102, 7360104)]
    expected += [(s, arm, rms) for _, s in CASES
                 for arm in ('full', 'low', 'short', '30', 'early', 'center', 'late')
                 for rms in (0, 1, 4)]
    positions = dict(early=19116, center=19516, late=19916)
    for (s, arm, rms), row in zip(expected, rows, strict=True):
        assert len(row) == 11 and row[:4] == [str(s), arm, str(rms), str(positions.get(arm))]
        for i in (5, 6):
            assert (row[i] == 'None') == (row[4] == 'None')
            if row[3] != 'None' and row[i] != 'None':
                assert int(row[i])-int(row[3]) == int(row[i+2])
                assert abs(int(row[i])-int(row[4])) <= 16
            else:
                assert row[i+2] == 'None'
    assert [row[7] for row in rows[:2]] == ['4', '-1']
    for row in rows[:2]:
        print('prior', row[0], 'before after', row[7:9], 'samples', row[9:])
    for rms in ('0', '1', '4'):
        data = [r for r in rows[2:] if r[2] == rms]
        fades = [r for r in data if r[3] != 'None']
        controls = [r for r in data if r[3] == 'None']
        assert (len(fades), len(controls)) == (12, 16)
        print('rms', rms, 'unlocated', sum(r[4] == 'None' for r in fades),
              'false', sum(r[4] != 'None' for r in controls))
        for i in (7, 8):
            errors = [abs(int(r[i])) for r in fades if r[i] != 'None']
            print('exact, abs sum, max', errors.count(0), sum(errors), max(errors, default=None))
        print('gain loss', sum(r[7] != '0' and r[8] == '0' for r in fades),
              sum(r[7] == '0' and r[8] != '0' for r in fades))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    audit(Path(sys.argv[1]))
