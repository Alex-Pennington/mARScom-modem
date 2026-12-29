"""Compare the final log and projected accepted verdict using local #100 rep/0."""
from hashlib import sha256
from pathlib import Path
import sys

from arm808 import PINS, verify


def summarize(obs):
    h = obs['header']
    assert all(h[k] == '1' for k in ('stream_ok', 'stream_eom', 'blocks_same', 'blocks_pass'))
    assert len(obs['records']) == 22
    delivered = []
    for j, ((data, passed), gate) in enumerate(zip(obs['records'], obs['gates'], strict=True)):
        index, scored, span, threshold, block, floor, end = gate
        assert j == int(index) and scored == '1' and passed == 1
        assert float(span) >= float(threshold) == 1.5 and float(block) >= float(floor) == .5
        if data:
            delivered.append((float(block), j))
    assert len(delivered) == 22
    weakest, index = min(delivered)
    assert abs(weakest-float(h['blocks_worst'])) <= .0051
    assert abs(float(h['stream_q'])-float(span)) <= .0051
    assert int(end) == 1920
    return float(span), weakest, index


def run(source, folder):
    for name, pin in PINS.items():
        assert sha256((source/name).read_bytes()).hexdigest() == pin
    doc = verify(source, folder, 'rep/0', 8030101)
    for row in doc['rows']:
        assert row['stock']['whole'] == row['trial']['whole']
        for side in ('stock', 'trial'):
            obs = row[side]
            q, minimum, block = summarize(obs)
            errors = row['score'][side]['errors']
            assert errors == (14 if row['label'] == 'noise' and side == 'stock' else 0)
            print(row['label'], side, q, minimum, block, errors)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run(*(Path(p).resolve() for p in sys.argv[1:]))
