"""Require all 12 prespecified native comparisons. Count each input once."""
from pathlib import Path
import sys
from check737 import audit


def check(timing, results):
    audit(timing)
    expected = {}
    for line in timing.read_text().splitlines():
        seed, arm, rms, center, _, _, estimated, *_ = line.split()
        if center == 'None':
            continue
        if seed.startswith('736'):
            group = 'prior'
        elif estimated != center:
            group = 'miss'
        elif (seed, arm) == ('7370101', 'early'):
            group = 'control'
        else:
            continue
        expected[seed, arm, rms] = group, int(estimated)-int(center)
    data = {'prior': [], 'miss': [], 'control': []}
    for line in results.read_text().splitlines():
        if not line.startswith('73'):
            continue
        seed, arm, rms, *numbers = line.split()
        group, shift = expected.pop((seed, arm, rms))
        delta, raw, blind, known, nb, nk, extra, removed, c0, c1, c2 = map(int, numbers)
        assert delta == shift and raw > 0 and blind-known == extra-removed
        assert 0 <= extra <= blind and 0 <= removed <= known
        assert 0 <= nb <= blind and 0 <= nk <= known
        assert {c0,c1,c2} <= {0,1}
        if not shift:
            assert not extra and not removed and nb == nk and c1 == c2
        data[group].append([raw, blind, known, not blind, not known, nb, nk,
                            extra, removed, c0, c1 and blind > 0, c2 and known > 0])
    assert not expected and list(map(len, data.values())) == [2, 7, 3]
    for label, rows in data.items():
        print(label, len(rows), list(map(sum, zip(*rows))))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    check(*(Path(s) for s in sys.argv[1:]))
