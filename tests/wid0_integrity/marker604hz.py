# SPDX-License-Identifier: GPL-3.0-or-later
"""Audit expected marker positions without changing receiver decisions."""
from stages604hy import released, inspect_word, replay

CASES = [(17, -5, 75, 20, 2, 0, 300, 2350, 1),
         (37, -5, 75, 20, .5, 6, 450, 2550, 1),
         (45, -5, -75, -20, 1, -6, 300, 2700, 1),
         (13, -5, 75, 20, .5, 6, 450, 2550, 1)]

EOM = bytes.fromhex('4b65a5b2')
EXPECTED = {17: (49, 9, 17, 17), 37: (21, 4, 4, 4),
            45: (13, 2, 12, 12), 13: (46, 2, 22, 0)}


def errors(a, b):
    if len(a) != len(b):
        raise ValueError('unequal evidence')
    return sum((x ^ y).bit_count() for x, y in zip(a, b))


def first_marker(buf):
    bits = ''.join(f'{x:08b}' for x in buf)
    return bits.find(''.join(f'{x:08b}' for x in EOM))


def classify(ref, buf):
    """Counterfactuals only over released bytes. Never append a missing bit."""
    n = len(ref)
    coverage = min(len(buf), n)
    marker = buf[n:n+4]
    expected = ref + EOM
    last = ((n-1)//5)*5
    fixed = bytearray(buf)
    for i in range(last, min(last+5, len(buf), len(expected))):
        fixed[i] = expected[i]
    payload_only = ref[:coverage] + buf[coverage:]
    return dict(payload=coverage*8, bad=errors(ref[:coverage], buf[:coverage]),
                marker=len(marker)*8, corrupt=errors(marker, EOM[:len(marker)]),
                payload_only=first_marker(payload_only) == n*8,
                mixed=first_marker(fixed) == n*8,
                exact_mixed=first_marker(fixed) == n*8 and fixed[:n] == ref)


def check_marker(key, result):
    expected = {17: (392, 32, 4), 37: (168, 32, 12),
                45: (104, 32, 7), 13: (200, 0, 0)}
    actual = result['payload'], result['marker'], result['corrupt']
    if actual != expected[key] or result['payload_only'] or (
            result['mixed'] != (key != 13) or result['exact_mixed'] != (key != 13)):
        raise ValueError('marker evidence or counterfactual changed')


def check_stages(key, info, segments):
    expected = {
        17: [(0, 0), (0, 0), (17, 4), (17, 4)],
        37: [(5, 16), (4, 12), (4, 12), (4, 12)],
        45: [(12, 10), (17, 9), (12, 7), (12, 7)],
        13: [(0, 0), (22, 0), (22, 0), (0, 0)]}
    if segments != expected[key] or info['errors'] != [p+m for p, m in segments]:
        raise ValueError('word-stage errors changed')
    if key in (17, 45):
        values = info['delay'], info['best'], info['top8']
        if values != {17: (-20, 0, 0), 45: (10, 11, 14)}[key]:
            raise ValueError('recovery evidence changed')
    elif key == 37:
        if (info['delay'] != 0 or info['count'] != 33 or info['valid']
                or info['stats'][-1][1] != 1117 or info['ranks'] != [1, 1, 3, 3]
                or info['leaders'] != [0, 0, 28, 28]):
            raise ValueError('split vote changed')
    elif info['count'] != 1 or not info['valid']:
        raise ValueError('singleton changed')


def assess(key, snr, out, log):
    ref, arms, stages = released(out, log)
    state = arms[0][0]
    blocks = state[4]
    n, idx, before, after = EXPECTED[key]
    selected = (key == 13) == (snr > 0)
    if n != len(ref):
        raise ValueError('fixture length')
    results = []
    for a in range(len(arms)):
        buf = b''.join(bytes.fromhex(s[9+a]) for s in stages[:blocks])
        if first_marker(buf) != state[3]:
            raise ValueError('scan disagrees with receiver')
        result = classify(ref, buf)
        if selected:
            check_marker(key, result)
            start = idx*5
            stop = min(n, start+5)
            if state[2] or result['bad'] != (before, after)[a] or (
                    errors(buf[start:stop], ref[start:stop]) != result['bad']):
                raise ValueError('fragment damage mismatch')
        elif arms[a][2] != 0:
            raise ValueError('matched control no longer exact')
        results.append(result)
    stop = [s for s in log.splitlines() if s.startswith('Stop ')]
    if selected and key == 13:
        if blocks != 5 or len(stages) != 6 or stages[5][4:6] != ['1', '0'] or (
                stages[5][7] == stages[5][10]) or stop:
            raise ValueError('weak stop mismatch')
        weak = inspect_word(log, 5, int.from_bytes(ref[25:30], 'big'))
        if weak['errors'][:2] != [20, 24] or weak['quality'] != .18151:
            raise ValueError('weak disagreement changed')
        print('weak disagreement', weak)
    elif selected and (len(stages) != blocks or stop != [f'Stop {blocks} input']):
        raise ValueError('input exhaustion mismatch')
    print(key, snr, state, 'unreleased stages', len(stages)-blocks, stop, results)
    # Compare split segments without counting zero fill or guessing unobserved bits.
    for i in sorted({idx, (n-1)//5, n//5, (n+3)//5}):
        if i >= len(stages):
            continue
        start = i*5
        target = (ref+EOM)[start:start+5]
        npay = max(0, min(5, n-start))
        segments = []
        for value in stages[i][7:11]:
            word = bytes.fromhex(value)[:len(target)]
            segments.append((errors(word[:npay], target[:npay]),
                             errors(word[npay:], target[npay:])))
        info = inspect_word(log, i, int.from_bytes(target.ljust(5, b'\0'), 'big'))
        if selected and i == idx:
            check_stages(key, info, segments)
        print(i, 'released' if i < blocks else 'withheld', segments, info)
    return results


if __name__ == '__main__':
    replay(CASES, assess)
