# SPDX-License-Identifier: GPL-3.0-or-later
"""Replay frozen Walsh training edits on isolated raw observations. Shadow only."""
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np

import kit604hs
import symbols604ij as digits
from compose604ik import effects, report as composition
from labels604ao import rescore
from local604ih import encode
from train603c import closed

ib = digits.ib
WORDS = {4909261: 4, 4808118: 3}
INDICES = (2, 6, 11, 14, 15, 16)

CAPTURE = r'''
        if (visits604 == 1) {
            const long word = (pos-in.start_sym)/(nsym*kWalshLen)-1;
            for (int j = 0; j < 40; ++j) {
                auto edited = training;
                edited[(j+34)%40] ^= 1;
                std::fprintf(stderr,"Edit %ld %d %d %010llx %010llx %010llx %010llx\n",
                    word,visits604,j,emit604(edited),emit604(replay604(edited,corr)),
                    emit604(replay604(edited,mid604)),emit604(replay604(edited,raw604)));
                for (int o = 0; o < NF; ++o) {
                    std::fprintf(stderr,"Obs %ld %d %d %d %d",word,j,o,NF,int(used[j][o]));
                    for (int k = 0; k < 4; ++k) {
                        const auto z = raw604[j][4*o+k];
                        std::fprintf(stderr," %a %a",z.real(),z.imag());
                    }
                    std::fputc('\n',stderr);
                }
            }
        }
        '''


def build(dest):
    base = kit604hs.build

    def finish(path):
        current = kit604hs.instrument

        def capture(header, replace):
            current(header, replace)
            key = 'if (a == other604 &&'
            replace(header, key, CAPTURE+key)
        with patch.object(kit604hs, 'instrument', capture):
            base(path)
    with patch.object(kit604hs, 'build', finish):
        digits.build(dest)


def unpack(records, word):
    if not records:
        raise ValueError('missing raw observations')
    nf = int(records[0][4])
    if nf < 1 or len(records) != 40*nf:
        raise ValueError('incomplete observation grid')
    z = np.empty((40, nf, 4), complex)
    used = np.empty((40, nf), bool)
    for n, row in enumerate(records):
        j, o = divmod(n, nf)
        if (len(row) != 14 or tuple(map(int, row[1:5])) != (word, j, o, nf)
                or row[5] not in ('0', '1')):
            raise ValueError('mismatched observation')
        used[j, o] = row[5] == '1'
        vals = list(map(float.fromhex, row[6:]))
        z[j, o] = [complex(x, y) for x, y in zip(vals[::2], vals[1::2])]
    if not np.isfinite(z).all():
        raise ValueError('nonfinite observation')
    return z, used


def mutate(labels, changes):
    edited = labels.copy()
    seen = set()
    for j, mask in changes:
        if not 0 <= j < 40 or j in seen or mask not in (1, 2, 3):
            raise ValueError('invalid digit intervention')
        edited[j] ^= mask
        seen.add(j)
    return edited


def check(seed, paired):
    out, log, digest = paired
    word = WORDS[seed]
    if digits.ANCHORS[seed, word] != (0, 1):
        raise ValueError('unexpected anchor')
    ib.assess(seed, out, log)
    digits.mid.report(seed, out, log)
    def arm(tag):
        return out, '\n'.join(s for s in log.splitlines() if not s.startswith(('Obs ', tag))), digest
    composition(seed, arm('Sub '), arm('Edit '))
    obs = [s.split() for s in log.splitlines() if s.startswith('Obs ')]
    z, used = unpack(obs, word)
    def rows(tag):
        return [s.split() for s in log.splitlines() if s.startswith(f'{tag} {word} 1 ')]
    anchor, = rows('View')
    labels = encode([int(anchor[3], 16)])[0]
    cache = {}

    def replay(changes):
        key = tuple(sorted(changes))
        if key not in cache:
            bits = closed(rescore(z, used, mutate(labels, key)))
            cache[key] = int.from_bytes(np.packbits(bits).tobytes(), 'big')
        return cache[key]

    control = int(anchor[-1], 16)
    if replay(()) != control:
        raise ValueError('anchor drift')
    for r in rows('Sub'):
        if replay(((int(r[3]), int(r[4])),)) != int(r[-1], 16):
            raise ValueError('isolated substitution drift')
    misses = []
    for group, r in zip(effects(), rows('Edit'), strict=True):
        if replay(group) != int(r[-1], 16):
            raise ValueError('complete edit drift')
        if replay(group) != control and all(replay((x,)) == control for x in group):
            misses.append(int(r[3]))
    if tuple(misses) != (INDICES if seed == 4909261 else ()):
        raise ValueError('missed edit set changed')
    return replay, control


def counts(replay, control, order, indices=INDICES):
    groups = effects()
    found = {}
    totals = []
    for bit in indices:
        n = 0
        for changes in combinations(groups[bit], order):
            if changes not in found:
                found[changes] = replay(changes) != control
            n += found[changes]
        totals.append(n)
    return tuple(totals), len(found), sum(found.values())


def first_failure(replay, control, bit):
    group = effects()[bit]
    if replay(group) == control:
        raise ValueError('expected a failing full edit')
    for order in range(3, 11):
        n = counts(replay, control, order, (bit,))[0][0]
        if n:
            return order, n


def negatives(replay, control):
    return tuple(i for i, group in enumerate(effects())
                 if replay(group) == control and all(replay((x,)) == control for x in group))


def compare(traces):
    if set(traces) != set(WORDS) or len({x[2] for x in traces.values()}) != 2:
        raise ValueError('two distinct waveform fixtures required')
    data = {seed: check(seed, traces[seed]) for seed in WORDS}
    test, control = data.values()
    primary = [counts(*d, 2) for d in (test, control)]
    if primary != [((0, 3, 3, 3, 6, 3), 233, 11), ((0,)*6, 233, 0)]:
        raise ValueError('different pair response')
    print('Pairs per group, distinct pairs, distinct failures', primary)
    # Follow-up checks chosen after the primary failed. No new receiver calls.
    order, hits = first_failure(*test, 2)
    if (order, hits) != (3, 5) or counts(*control, order, (2,)) != ((0,), 120, 0):
        raise ValueError('different triple response')
    idx = negatives(*test)
    if len(idx) != 24 or not set(idx).issubset(negatives(*control)):
        raise ValueError('unexpected negative set')
    false = [counts(*d, 2, idx) for d in (test, control)]
    if [(sum(x > 0 for x in a), n, k) for a, n, k in false] != [(8, 702, 11), (0, 702, 0)]:
        raise ValueError('different specificity')
    print('First failure order, failures at that order', order, hits)
    print('Negative groups, distinct pairs, distinct failures', false)


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        build(root/'trace')
        traces = {}
        for args in ib.inputs():
            seed = int(args[0])
            if seed in WORDS:
                if seed in traces:
                    raise ValueError('duplicate fixture')
                traces[seed] = ib.hy.paired(root/'trace', args, root/'wave')
        compare(traces)
