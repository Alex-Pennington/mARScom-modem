# SPDX-License-Identifier: GPL-3.0-or-later
"""Decision-level counterexamples. These are constructed states, never channel trials."""
from collections import Counter

import cw05
import cw06
import cw59
from cw01_stock import check
from cw45_audit import MARKER
from cw60_audit import blind


def stages(msg, arm, alternate=None):
    frame = (msg+MARKER).ljust(20, bytes(1))
    result = []
    for j in range(0, 20, 5):
        last = int.from_bytes(frame[j:j+5], 'big')
        first = int.from_bytes(alternate[5:10], 'big') if j == 5 and alternate else last
        result.append(f'{arm} 0.48 1 0 {first} {last} {last}')
    return result


def line(msg, arm):
    prefix = ('0 0 1 6552', '40 40 0 0', '20 20 0 0')[arm]
    tail = '3 1 8832 nine-fixed' if not arm else '0 0 -1 -'
    return f'{prefix} 1 0 1 7 17 1 1 {8*len(msg)} 4 {tail} {msg.hex()}'


def example(size, bit, competing, error_mask):
    # Two local views, one intentionally chosen bit in word two. The native
    # decision is held fixed. A competing native first pass still rescores exactly.
    native = bytes(range(size))
    other = bytearray(native)
    other[5+bit//8] ^= 1 << (bit % 8)
    changed = bytes(other)
    a, b = (changed if error_mask & k else native for k in (1, 2))
    data = ['constructed', 'no-reference', line(native, 0)]
    data += stages(native, 0, changed if competing else None)
    data += ['observer 0 1 1 5696 5696 5696 0 0 0', line(a, 1), line(b, 2)]
    data += stages(a, 1)+stages(b, 2)
    return data


def compare(data):
    native = cw05.parse(data[2])
    times = list(map(int, data[7].split()[4:]))
    views = [cw06.alternative(row)[2] for row in data[8:10]]
    frozen = cw59.flag(native, times, views, data[10:])
    check(frozen == blind(data), 'independent decision mismatch')
    first, second, last = map(int, data[4].split()[-3:])
    check(last == int.from_bytes(native.got[5:10], 'big'), 'native stage')
    return frozen, first != second


def challenge():
    counts = Counter()
    for size in (14, 15):
        for bit in range(40):
            for competing in (False, True):
                for mask in range(4):
                    data = example(size, bit, competing, mask)
                    hit, competition = compare(data)
                    check(competition == competing, 'competition construction')
                    group = ('both exact', 'first wrong', 'second wrong', 'shared wrong')[mask]
                    key = (size, competing, group)
                    counts[key] += int(hit)
    return counts


if __name__ == '__main__':
    for (size, competing, group), hits in challenge().items():
        print(size, 'competing' if competing else 'stable', group, hits, 'flags of 40')
