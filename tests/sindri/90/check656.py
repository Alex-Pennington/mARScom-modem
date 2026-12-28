"""Validate paired endpoint and tracker summaries on the documented toolchain."""
from pathlib import Path
import sys

from shift656 import SEEDS
from survey654 import parse, require, SIDES


def check(lines):
    rows = {}
    for line in lines:
        r = parse(line)
        key = (r['seed'], r['side'], r['label'], r['shift'])
        require(key not in rows, 'duplicate')
        e, = r['events']
        require(e['ok'] and e['sync'] and e['eom'] and e['detected'] == '12'
                and e['il'] == 'long' and e['bit'] == 8*e['n'] == r['expected']
                and e['boundaries'] == [62] and e['blocks'] == e['eq'] == 1
                and len(e['tau']) == 65 and abs(e['start'] - 37280.7225) < 0.0001,
                'native endpoint or block mismatch')
        if r['label'] != 'ramp-full':
            require(e['exact'] and not e['errors'] and not e['span'], 'control')
        if r['shift'] is not None:
            require(r['turn'] == 31766 + r['shift'], 'turn position')
        rows[key] = e
    require(len(rows) == 32, 'coverage')
    targets = iter([(7,[73,74],.3682), (12,[217,219],.3468), (18,[118,132],.3260),
                    (3,[74,74],.3681), (11,[213,216],.3467), (22,[72,219],.3272)])
    for seed in SEEDS:
        def pair(arm, shift=None):
            a, b = (rows[seed, side, arm, shift] for side in SIDES)
            require(a == b, 'recorded diagnostics differ')
            return a
        require(pair('full')['bit'] == 1920 and pair('short')['bit'] == 960, 'control length')
        for index, shift in enumerate((-1280,0,1280), 19):
            a, b = pair('ramp-full',shift), pair('dip-full',shift)
            count, span, delta = next(targets)
            require(a['bit'] == b['bit'] == 1920 and a['errors'] == count and
                    a['span'] == span and not a['exact'], 'payload')
            changes = [(i, x-y) for i,(x,y) in enumerate(zip(a['tau'], b['tau'])) if x != y]
            require(changes and changes[0][0] == index and
                    abs(changes[0][1] - delta) <= 0.0001, 'first timing difference')
            print(seed, shift, count, span, index, round(changes[0][1],4))


if __name__ == '__main__':
    check(Path(sys.argv[1]).read_text().splitlines())
