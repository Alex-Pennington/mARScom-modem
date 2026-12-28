"""Score only after capture. Truth and lag references do not enter the receiver."""
import array
import json
import math
from pathlib import Path
import sys

from grid630 import read
from inversion642 import require, distance
from stage643 import TAGS


def signed(x, y):
    den = math.sqrt(sum(abs(z)**2 for z in x)*sum(abs(z)**2 for z in y))
    return round(sum((a*b.conjugate()).real for a, b in zip(x, y))/den, 5) if den else None


def projections(rx, tx):
    require(len(tx) == len(rx) == 34560, 'three complete blocks')
    result = {}
    for start, end in ((0, 5), (5, 288), (288, 576), (576, 864)):
        p = {}
        for lane, offset in [('data', 0), ('probe', 20)]:
            indices = [40*f+offset+j for f in range(start, end) for j in range(20)]
            p[lane] = signed([rx[i] for i in indices], [tx[i] for i in indices])
        result[start] = p
    return result


def encoded(payload):
    state = 0
    output = []
    for v in payload:
        for i in range(8):
            state = (state >> 1) | (((v >> i) & 1) << 6)
            output.extend((state & m).bit_count() % 2 for m in (0x5b, 0x79))
    return output


def boundary(v, truth):
    # The two columns per bit use the receiver's additive 127 +/- LLR metric.
    # All candidate histories start in state zero and have remerged after
    # 12 steps (six free information bits followed by six fixed bits).
    def cost(mask):
        prefix = bytes((truth[0] ^ mask, truth[1]))
        return sum(127 + (x if b else -x) for x, b in zip(v[:24], encoded(prefix)))
    costs = [cost(m) for m in range(64)]
    return dict(best=[i for i, x in enumerate(costs) if x == min(costs)],
                excess=costs[0]-min(costs))


def scores(d, prior):
    def binary(name):
        return (d/('v.'+name)).read_bytes()
    lines = (d/'log').read_text().splitlines()
    off, u, k = map(int, next(l for l in lines if l.startswith('OFFSET')).split()[1:])
    require((u, k) == (20, 20), 'frame')
    votes = list(map(int, next(l for l in lines if l.startswith('VOTES')).split()[1:]))
    require(off == 4*(votes[1] > votes[0]), 'vote')
    aligned = next(l for l in lines if l.startswith('ALIGN')).split()[1:]
    tx = read(d/'v.tx')
    proj = {stage: projections(read(d/('v.'+stage)), tx) for stage in ('raw', 'phase', 'eq')}
    truth = (prior/'payload').read_bytes()
    marker = bytes.fromhex('d2a6a54d')
    bits = encoded(truth+marker)
    arms = {}
    for offset in (0, 4):
        v = array.array('b', binary('soft'+str(offset//4)))
        data = binary('bytes'+str(offset))
        require(len(v) >= len(bits) and len(data) >= 204, 'short trace')
        arms[offset] = {
            'sign_errors': sum((x < 0) != b for x, b in zip(v, bits) if x),
            'zero': v[:len(bits)].count(0),
            'first12': list(v[:12]),
            'bit_errors': distance(data[:200], truth),
            'marker_errors': distance(data[200:204], marker),
        }
        reference = truth if offset == 0 else bytes(x ^ 255 for x in truth)
        arms[offset]['prefix'] = boundary(v, reference)
        arms[offset]['actual_mask'] = (data[0] ^ reference[0]) & 63
    later = int(next(l for l in lines if l.startswith('END ')).split()[-2])
    absolute = int(aligned[0]) + later*9600 + int(aligned[2])
    require(binary('raw') == binary('phase'), 'unexpected phase tracking')
    positive = array.array('b', binary('soft0'))
    negative = array.array('b', binary('soft1'))
    require(len(positive) == len(negative), 'soft lengths')
    negated = sum(a == -b for a, b in zip(positive[:len(bits)], negative))
    require(negated == len(bits), 'paired sign reversal')
    for arm in arms.values():
        require(arm['prefix']['best'] == [arm['actual_mask']], 'nonunique prefix or mismatch')
    return dict(alignment=aligned, start=absolute, votes=votes, native=off,
                negated=negated, projections=proj, arms=arms)


if __name__ == '__main__':
    previous, out = map(Path, sys.argv[1:])
    for tag in TAGS:
        result = scores(out/tag, previous/tag)
        for key in ('bit_errors', 'marker_errors'):
            require(result['arms'][0][key] == 0, tag+' offset zero changed')
        print(json.dumps(dict(tag=tag, **result)))
