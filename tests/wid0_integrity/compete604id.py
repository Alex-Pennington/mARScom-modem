# SPDX-License-Identifier: GPL-3.0-or-later
"""Require physical score leaders to support a stable word. Fixed evidence only."""
import math
from pathlib import Path
from tempfile import TemporaryDirectory

from modes604ic import roster, stability, hy, hz, ib


def support(pick, words, scores):
    if (len(words) != len(scores) or len(set(words)) != len(words)
            or any(len(row) != 4 or not all(map(math.isfinite, row)) for row in scores)):
        raise ValueError('bad score rows')
    if pick is None or len(words) < 2:
        return False, False, False
    yes = []
    for col in zip(*scores):
        order = sorted(range(len(words)), key=col.__getitem__, reverse=True)
        yes.append(words[order[0]] == pick and col[order[0]] - col[order[1]] > 1e-8)
    return all(yes[:2]), all(yes[2:]), all(yes)


def measure(source, i, log):
    parts = [s.split() for s in log.splitlines() if s.split()[1] == str(i)]
    rows = [(int(p[2]), *(int(x, 16) for x in p[3:])) for p in parts if p[0] == 'View']
    scores = [tuple(map(float, p[2:])) for p in parts if p[0] == 'Scores']
    words = list(dict.fromkeys(a for _, _, a, b in rows if a == b))
    _, _, pick = stability(rows)
    stage, = [p for p in parts if p[0] == 'Stage']
    if (source == 'delay') != (stage[8] != stage[9]):
        raise ValueError('wrong subset')
    flags = support(pick, words, scores)
    return pick, flags


def effect(stock, buf, ref, eom):
    if stock == buf:
        return 'same'
    if not eom:
        return 'fragment'
    if hz.first_marker(buf) != 8*len(ref):
        return 'endpoint'
    if buf[:len(ref)] != ref:
        return 'lost exact' if stock[:len(ref)] == ref else 'changed wrong'
    return 'corrected'


def report(fetch):
    records = {}
    for source, args, indices in roster():
        if source == 'historical':
            continue
        seed = int(args[0])
        out, log = fetch(source, args)
        ref, arms, stages = hy.released(out, log)
        state = arms[0][0]
        stock = b''.join(bytes.fromhex(s[9]) for s in stages[:state[4]])
        if hz.first_marker(stock) != state[3]:
            raise ValueError('first marker mismatch')
        record = records.setdefault(seed, (ref, state, stock, {}))
        if record[:3] != (ref, state, stock):
            raise ValueError('inconsistent stock across probes')
        for i in indices:
            if i >= state[4] or i in record[3]:
                raise ValueError('unreleased or repeated word')
            record[3][i] = (source, *measure(source, i, log))
    if len(records) != 12 or sum(len(r[3]) for r in records.values()) != 14:
        raise ValueError('incomplete panel')
    results = {}
    for col, label in enumerate(('gain', 'phase', 'all')):
        for subset in ('delay', 'ordinary', 'both'):
            matches, changes, wrong = [], [], []
            verdicts = {}
            for seed, (ref, state, stock, word_map) in records.items():
                buf = bytearray(stock)
                for i, (source, pick, flags) in word_map.items():
                    if (subset != 'both' and subset != source) or not flags[col]:
                        continue
                    matches.append((seed, i))
                    word = pick.to_bytes(5, 'big')
                    start = 5*i
                    if word != (ref+hz.EOM)[start:start+5]:
                        wrong.append((seed, i))
                    if word != stock[start:start+5]:
                        changes.append((seed, i))
                        buf[start:start+5] = word
                decision = effect(stock, buf, ref, state[2])
                if decision != 'same':
                    verdicts[seed] = decision
            results[label, subset] = (len(matches), len(changes), len(wrong), verdicts)
            print(label, subset, *results[label, subset])
    return results


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        d = Path(tmp)
        ib.build(d/'delay')
        hy.build(d/'ordinary')
        report(lambda source, args: hy.paired(d/source, args, d/'wave')[:2])
