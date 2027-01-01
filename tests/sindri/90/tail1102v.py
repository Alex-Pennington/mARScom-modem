# SPDX-License-Identifier: GPL-3.0-or-later
"""Can unrelated later noise mask a full 1200S false approval?"""
from collections import Counter
import hashlib
import json
from pathlib import Path
import resource
import sys

import numpy as np
import twins1102u as u
from twins1102u import s, t, q, require

OLD = {11034012: 0, 11035002: 1}
GROUPS = (tuple(OLD), range(11036000, 11036004), range(11036010, 11036014))
ERRORS = t.OFF[:2]


def taper(clean, flat, width, block):
    """Change only the noise component after the specified block."""
    start = (block+1)*36*width
    require(block in (0, 1) and width > 0 and len(clean) == len(flat) >= 144*width, 'size')
    result = flat.copy()
    i = np.arange(len(flat)-start)
    result[start:] -= .5*np.minimum(i/width, 1.)*(flat[start:]-clean[start:])
    require(result[:start].tobytes() == flat[:start].tobytes() and
            not np.array_equal(result[start:], flat[start:]), 'unmatched')
    result.flags.writeable = False
    return result


def audit(rows, cases):
    require(len(rows) == len(cases), 'coverage')
    c = Counter()
    for row, (block, bits) in zip(rows, cases, strict=True):
        x = row['baseline']
        require((row['block'], tuple(row['bits'])) == (block, bits)
                and len(x['windows']) == 4 and x['cpu'] > 0 and x['last']
                and tuple(x['screened']) == q.apply(tuple(x['raw']), x['single'])
                and tuple(x['whole']) == q.apply(tuple(x['screened']), x['pair']), 'decision')
        tag, n, approved = x['whole']
        require(type(n) is int and type(approved) is bool and 0 <= n <= 360
                and tag in (q.OK, q.OPEN, q.WRONG) and (tag == q.OK) == (n == 360) == approved
                and (tag != q.WRONG or n == 0), 'credit')
        c['ns'] += x['cpu']
        if bits:
            c['wrong_trials'] += 1
            c['raw_false'] += x['raw'][2]
            c['false'] += approved
            c['bad_partial'] += not approved and n > 90*block+bits[0]//8
        else:
            c['truth_trials'] += 1
            c['true'] += approved
    return c


# Reference checks for this experiment, separate from scoring.
REFERENCE = {
    11034012: '1db076b6cad931180fc9270bd3e33fe8f3fe763a052f36d3bca01a47a064efad',
    11035002: 'f69a29acb99431ea85481aa3e2ff21efc47fff58d3196d0ae73b6d1f6a528c9d',
}


def verify_observation(seed, runs):
    """Check each claim separately, keeping shared flat truths out of double counts."""
    blocks = (OLD[seed],) if seed in OLD else (0, 1)
    require(set(runs) == {-1, *blocks} and len(runs[-1]) == len(blocks)+1, 'pair roster')
    for i, b in enumerate(blocks):
        require(len(runs[b]) == 2, 'matched pair')
        old = runs[-1][i+1]
        true, altered = runs[b]
        require(tuple(true['whole']) == s.BASE, 'lost truth')
        if seed in OLD:
            prior = (q.OPEN, (89, 269)[b], False)
            require(tuple(old['whole']) == tuple(runs[-1][0]['whole']) == prior
                    and u.failed(old) == ({1}, {3})[b]
                    and not u.failed(altered) and altered['last'] == 'real'
                    and all(tuple(altered[k]) == s.BASE for k in ('raw', 'screened', 'whole')),
                    'selected result')
            for a in (old, altered):
                win = a['windows'][b]
                require(win['fit'] and win['consistent'] and win['supported']
                        and (win['far_p'], win['far_d'], win['need']) == (0, 1, 2),
                        'selected window')
        else:
            require(tuple(runs[-1][0]['whole']) == s.BASE, 'flat truth')
            for a in (old, altered):
                w = a['windows'][b]
                require(tuple(a['whole']) == (q.WRONG, 0, False)
                        and not w['consistent'] and w['fit'] and w['far_d'] >= w['need'],
                        'independent altered')


def main(root, exe, old, out, group, *, verify=False):
    require(group in range(3) and not out.is_relative_to(Path(__file__).resolve().parents[3])
            and out != old, 'scope')
    cc, rc = q.load(root)
    q.verify_layout(rc)
    seen = set()
    totals = [Counter(), Counter()]
    for g in range(group+1):
        for seed in GROUPS[g]:
            truth, (_, flat) = u.twins(rc, exe, seed)
            clean = q.k.j.h.sample(rc, q.symbols(exe, q.MODE, truth, False), False)
            blocks = (OLD[seed],) if not g else (0, 1)
            runs = {}
            for arm in (-1, *blocks):
                wave = flat if arm < 0 else taper(clean, flat, 40*rc.SPS, arm)
                sha = hashlib.sha256(wave.tobytes()).hexdigest()
                require(sha not in seen, 'reused input')
                seen.add(sha)
                cases = (s.TRUE,)+tuple(ERRORS[b] for b in (blocks if arm < 0 else (arm,)))
                if not g and arm < 0:
                    n, k, h, saved = json.loads((old/f'{seed}-1.json').read_text())
                    require((n, k, h) == (seed, 1, sha), 'reference')
                    u.audit(saved)
                    rows = [saved[0], saved[3+OLD[seed]]]
                    require(rows[1]['baseline']['whole'][1] == (89, 269)[OLD[seed]], 'old credit')
                else:
                    path = out/f'{seed}-{arm+1}.json'
                    if g == group and not verify and not path.exists():
                        tmp = path.with_suffix('.part')
                        with tmp.open('x') as f:
                            values = list(u.measure(cc, rc, exe, truth, wave, cases=cases))
                            audit(values, cases)
                            json.dump([seed, arm, sha, values], f, allow_nan=False)
                        tmp.rename(path)
                    n, k, h, rows = json.loads(path.read_text())
                    require((n, k, h) == (seed, arm, sha), 'stale')
                c = audit(rows, cases)
                runs[arm] = [r['baseline'] for r in rows]
                if g == group:
                    totals[int(arm >= 0)].update(c)
            if verify:
                if not g:
                    require(sha == REFERENCE[seed], 'selected waveform')
                verify_observation(seed, runs)
            if g == group:
                for i, b in enumerate(blocks):
                    x, y = runs[-1][i+1], runs[b][1]
                    z = runs[-1][0], runs[b][0]
                    print(seed, b, [a['whole'][1] for a in z], [a['whole'][1] for a in (x, y)],
                          x['windows'][b] == y['windows'][b], [sorted(u.failed(a)) for a in (x, y)],
                          [round(y[k][0], 3) for k in ('single', 'pair')], flush=True)
    print([dict(c) for c in totals], resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)


if __name__ == '__main__':
    main(Path(sys.argv[1]), str(Path(sys.argv[2]).resolve()), Path(sys.argv[3]).resolve(),
         Path(sys.argv[4]).resolve(), int(sys.argv[5]), verify=sys.argv[6:] == ['--verify'])
