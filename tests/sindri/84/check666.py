"""Check retained first-block evidence, then the predeclared disjoint codec controls."""
from collections import Counter
from pathlib import Path
import subprocess
import sys


def require(value, message):
    if not value:
        raise ValueError(message)


def measure(exe, paths):
    output = subprocess.check_output([exe, *paths], text=True)
    for line in output.splitlines():
        key, off, a, b, signs = line.rsplit(' ', 4)
        require(len(signs) == 281 and set(signs) <= set('01'), 'frame inventory')
        yield key, int(off), int(a), int(b), signs


def check(exe, *roots):
    require(len(roots) == 3, 'supply 646, 647, 652 in order')
    rows = {}
    for root, expected in zip(roots, (22, 22, 28)):
        paths = sorted(x.parent for x in root.glob('*/*/eq.stream'))
        require(len(paths) == expected, 'missing trace')
        for path, (key, off, a, b, signs) in zip(paths, measure(exe, paths), strict=True):
            require(Path(key) == path and (a == 0) != (b == 0) and max(a,b) in (685,686),
                    'replay outcome')
            log = (path/'observe.log').read_text().splitlines()
            vote, = (x.split() for x in log if x.startswith('SIGN646 stream '))
            require(int(vote[2]) >= 11520 and int(vote[3][0]) == off, 'native sign')
            with (path/'eq.stream').open('rb') as f:
                block = f.read(11520*8)
            row = a, b, signs
            require(rows.setdefault(block, row) == row, 'inconsistent shared block')

    good = [s for a, b, s in rows.values() if a == 0]
    bad = [s for a, b, s in rows.values() if b == 0]
    require((len(good), len(bad)) == (35,17), 'distinct blocks')
    length = 1 + max(len(run) for s in good for run in s.split('0'))
    trigger = '1' * length
    require(length == 10 and all(trigger in s for s in bad), 'no separation')
    print('distinct native / opposite exact', len(good), len(bad), 'run', length)
    print('first crossing, inclusive frame', sorted(Counter(
        5 + s.index(trigger) + length - 1 for s in bad).items()))

    counts = Counter()
    ends = [20,28,36,52,76,100,144,200,264,288]
    keys = [f'{seed}/{k}' for seed in (6660101,6660102) for k in ['positive','negative',*ends]]
    for want, (key, off, a, b, signs) in zip(keys, measure(exe, ['--controls']), strict=True):
        require(key == want, 'control order')
        end = key.split('/')[1]
        require(off == (0 if end == 'positive' else 4), 'control polarity')
        n = min(286, int(end)) - 8 if end.isdigit() else 0
        require(signs == '000' + '1'*n + '0'*(278-n), 'probe trajectory')
        outcome = 'native' if not a else 'opposite' if not b else 'neither'
        counts[outcome, trigger in signs, signs.count('1') > 140] += 1
        print(key, a, b, outcome)
    require(counts == {('native',False,False):4, ('native',True,False):10,
                       ('opposite',True,True):4, ('neither',True,False):4,
                       ('neither',True,True):2}, 'disjoint outcomes')
    print('exact sign, run flag, majority flag', sorted(counts.items()))


if __name__ == '__main__':
    check(*(Path(x).resolve() for x in sys.argv[1:]))
