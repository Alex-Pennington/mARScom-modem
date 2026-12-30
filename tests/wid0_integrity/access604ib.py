# SPDX-License-Identifier: GPL-3.0-or-later
"""Shadow paired rescores after changed delay recovery. Never substitute a word."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import math

import kit604hs
import marker604hz
import stages604hy as hy
from views604hw import stats

# Seed -> {changed index: (incoming errors, stock errors)}
EXPECTED = {40126412: {8: (29, 17)}, 40126433: {2: (22, 20), 5: (21, 23)},
            40126448: {2: (17, 20)}, 40126417: {9: (0, 21)}, 40126445: {2: (26, 19)},
            4808118: {3: (5, 0)}, 4803671: {6: (21, 0)},
            4909261: {4: (7, 0)}, 4909157: {3: (17, 0)}}
CONTROLS = [(4808118, -5, 75, 20, 1, -6, 300, 2700, 1),
            (4803671, -3, -75, -20, 2, 6, 300, 2350, 1),
            (4909261, -5, -75, -20, 1, 0, 450, 2550, 2),
            (4909157, -3, -75, -20, 1, 6, 300, 2700, 2)]


# Reproduction checks only. These never enter the instrumented receiver.
CHECKS = {
    (40126412, 8): (7, 0, 0, (26, 26, 26, 26)),
    (40126433, 2): (43, 976, 0, (0, 0, 0, 0)),
    (40126433, 5): (118, 34, 2, (19, 21, 0, 0)),
    (40126448, 2): (45, 632, 2, (0, 0, 13, 0)),
    (40126417, 9): (1, 1536, 1, (0, 0, 0, 0)),
    (40126445, 2): (37, 52, 0, (19, 19, 0, 0)),
    (4808118, 3): (1, 407, 0, (0, 0, 0, 0)),
    (4803671, 6): (43, 1072, 0, (0, 0, 0, 0)),
    (4909261, 4): (8, 334, 0, (0, 0, 0, 0)),
    (4909157, 3): (24, 352, 0, (0, 0, 0, 0))}


def inputs():
    for (_, level), args in hy.inputs(hy.CASES + marker604hz.CASES):
        if level < 0 and int(args[0]) in EXPECTED:
            yield args
    for seed, *params, order in CONTROLS:
        yield list(map(str, [seed, 'short', *params, 'dual', 'both', order]))


def build(dest):
    base = kit604hs.build

    def finish(path):
        current = kit604hs.instrument

        def shadow(header, replace):
            current(header, replace)
            replace(header,
                    'pending.empty() && (!(bq < 0.32 && alt_wins) || '
                    '(recovery_delay_measured && recovery_delay == 0)) && v != refined',
                    'bq < 0.32 && alt_wins && recovery_delay_measured && '
                    'recovery_delay != 0 && firstRef604 != recovered604')
            replace(header, 'if (changed) refined = shared604[leader];',
                    '// Observation only. Both arms retain the native word.')
            replace(header, 'std::vector<int> result(channels);', r'''
            if (flat604) {
                auto input604 = std::find_if(ranked.begin(),ranked.end(),
                    [&](auto row){ return row.second == initial; });
                if (input604 == ranked.end()) throw std::logic_error("input absent");
                std::fprintf(stderr,"Win %ld %d %d %.17g %.17g\n",
                    (block-in.start_sym)/(40*kWalshLen),delay,
                    int(best.second == ranked.front().second),
                    best.first-input604->first,best.first-ranked.front().first);
            }
            std::vector<int> result(channels);''')
        with patch.object(kit604hs, 'instrument', shadow):
            base(path)

    with patch.object(kit604hs, 'build', finish):
        hy.build(dest)


def summarize(log, i, truth, entry, out):
    lines = [s.split() for s in log.splitlines() if s.split()[1] == str(i)]
    def rows(label):
        return [r[2:] for r in lines if r[0] == label]

    win, = rows('Win')
    delay, head = map(int, win[:2])
    delta, gain = map(float, win[2:])
    ranked = [int(w, 16) for w, in rows('Rank')]
    if len(ranked) != 1537 or not delay or entry not in ranked:
        raise ValueError('invalid recovery list')
    distance = min((out ^ x).bit_count() for x in ranked[:8])
    if (head != (out == ranked[0]) or distance > 2 or not 0 <= gain <= delta
            or (head and gain != 0)):
        raise ValueError('inconsistent winner')
    paths = [(int(n), int(v, 16), int(a, 16), int(b, 16)) for n, v, a, b in rows('View')]
    evidence = stats(paths, truth)
    proposals = list(dict.fromkeys(a for _, _, a, b in paths if a == b))
    scores = [tuple(map(float, s)) for s in rows('Scores')]
    vote, = rows('Joint')
    count, valid, change = map(int, vote[:3])
    if count != len(scores) or count != len(proposals):
        raise ValueError('inconsistent proposal count')
    leaders = []
    unique = True
    for col in zip(*scores):
        if not all(map(math.isfinite, col)):
            raise ValueError('nonfinite scores')
        order = sorted(range(count), key=col.__getitem__, reverse=True)
        if count > 1 and col[order[0]] - col[order[1]] <= 1e-8:
            unique = False
        leaders.append(proposals[order[0]])
    ok = unique and len(leaders) == 4 and len(set(leaders)) == 1
    if valid != ok or change != (ok and leaders[0] != out):
        raise ValueError('inconsistent leader')
    return dict(delay=delay, head=head, distance=distance, delta=delta, gain=gain,
                hits=[v[1] for v in evidence], nearest=[v[2] for v in evidence],
                count=count, valid=valid, change=change,
                errors=[(x ^ truth).bit_count() for x in leaders])


def assess(seed, stdout, log):
    ref, arms, stages = hy.released(stdout, log)
    if arms[0][:3] != arms[1][:3] or (seed < 40000000 and arms[0][2] != 0):
        raise ValueError('stock parity failed')
    if any(x[9] != x[10] for x in stages):
        raise ValueError('shadow changed word')
    changed = {int(x[1]) for x in stages if x[8] != x[9]}
    if changed != set(EXPECTED[seed]) or sorted(int(v[1]) for v in hy.votes(log)) != sorted(changed):
        raise ValueError('missing or extra call')
    results = {}
    for i, expected in EXPECTED[seed].items():
        word = (ref + marker604hz.EOM)[5*i:5*i+5]
        if len(word) != 5 or i >= arms[0][0][4]:
            raise ValueError('not a full released word')
        truth = int.from_bytes(word, 'big')
        entry, out = (int(x, 16) for x in stages[i][8:10])
        if tuple((v ^ truth).bit_count() for v in (entry, out)) != expected:
            raise ValueError('wrong incoming or final word')
        results[i] = summarize(log, i, truth, entry, out)
        r = results[i]
        if (r['count'], r['hits'][-1], r['distance'], tuple(r['errors'])) != CHECKS[seed, i]:
            raise ValueError('changed proposal evidence')
        if seed == 40126417 and (r['delay'] != -20 or abs(r['delta']-.005295277206) > 1e-8
                                 or abs(r['gain']-.004037838084) > 1e-8):
            raise ValueError('different marker overwrite')
        if seed == 40126412 and (r['hits'][1:3] != [0, 1] or not r['valid']):
            raise ValueError('different false confirmation')
        print(seed, i, results[i])
    return results


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        d = Path(tmp)
        build(d/'trace')
        for args in inputs():
            out, log, _ = hy.paired(d/'trace', args, d/'wave')
            assess(int(args[0]), out, log)
