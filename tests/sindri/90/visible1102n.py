# SPDX-License-Identifier: GPL-3.0-or-later
"""I28. Measure one remerged bit in 600S at matched support. No receiver runs."""
from collections import Counter
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import sys
from time import process_time_ns
from unittest.mock import patch

import numpy as np
from scipy.signal import fftconvolve

from check1102l import compare, k, load, require
from controls1102l import symbols

MODE = '600S'
FIRST = 11024000
DB = [5]*4 + [6]*4 + [None]
BITS, FRAMES = 360, 36


def positions(rc):
    require(rc.block_layout(MODE) == (BITS, FRAMES) and rc.TAIL == 2 and
            rc.CODE_WEIGHT == 10 and rc.REPEAT['600'] == 1, 'layout')
    order = rc.fetch_order(MODE)
    require(sorted(order) == list(range(720)), 'permutation')
    inverse = np.argsort(order)
    table = {}
    for bit in range(BITS-6):
        changes = [2*(bit+t)+j for t in range(7) for j, g in enumerate(rc.POLY)
                   if g & (64 >> t)]
        require(len(changes) == 10, 'weight')
        table[bit] = tuple(sorted(int(i//20*40+i%20) for i in inverse[changes]))
    return table


def layout(rc):
    table = positions(rc)
    visible = {i: sum(y < 34*40 for y in x) for i, x in table.items()}
    low = min(visible.values())
    minima = sorted(i for i in visible if visible[i] == low)
    require(len(minima) >= 2 and low < 10, 'no contrast')
    full = min(i for i in visible if visible[i] == 10)
    cases = [('truth', -1, -1, ())]
    for block in range(4):
        for label, i in [('first', minima[0]), ('last', minima[-1]), ('full', full)]:
            cases.append((label, block, i, tuple(x+block*1440 for x in table[i])))
    return low, cases, Counter(visible.values())


def measure(cc, rc, exe, index):
    low, cases, _ = layout(rc)
    seed, db = FIRST+index, DB[index]
    a, b = [np.random.default_rng(y) for y in np.random.SeedSequence(seed).spawn(2)]
    truth = a.bytes(180)
    clean = symbols(exe, MODE, truth, False)
    audio = k.j.h.sample(rc, clean, False)
    if db is not None:
        z = b.standard_normal(len(audio)) + 1j*b.standard_normal(len(audio))
        audio += fftconvolve(z, rc.rrc(), mode='same') * np.sqrt(.4*10**(-db/10))
    sha = hashlib.sha256(audio.tobytes()).hexdigest()
    audio.flags.writeable = False

    @lru_cache(20)
    def encode(data):
        return symbols(exe, MODE, data)

    ref = encode(truth)
    require(np.array_equal(clean[:5760], ref[:5760]), 'reference')
    for j, (label, block, i, expected) in enumerate(cases):
        altered = bytearray(truth)
        if block >= 0:
            bit = block*BITS+i
            altered[bit//8] ^= 1 << (bit % 8)
        claim = bytes(altered)
        idx = np.flatnonzero(abs(encode(claim)-ref) > .1)
        require(tuple(idx) == expected, 'transmitter mismatch')
        scores = {}
        for w in ((low, 10) if (index+j) % 2 else (10, low)):
            start = process_time_ns()
            with patch.object(rc, 'CODE_WEIGHT', w):
                verdict, credit, real, _ = compare(cc, rc, MODE, audio, claim, encode, False)
            scores[str(w)] = [verdict, credit, real, process_time_ns()-start]
        yield [seed, sha, label, block, i, scores]


def audit(rc, rows):
    low, cases, histogram = layout(rc)
    print('Visible weights', dict(histogram), 'test bits', [x[2] for x in cases[1:4]])
    keys = [(FIRST+j, lab, block, i) for j in range(len(DB)) for lab, block, i, _ in cases]
    wave, summary, changes = {}, {}, Counter()
    for key, (seed, sha, lab, block, i, scores) in zip(keys, rows, strict=True):
        require(key == (seed, lab, block, i), 'roster')
        require(len(bytes.fromhex(sha)) == 32 and wave.setdefault(seed, sha) == sha, 'pair')
        require(set(scores) == {'10', str(low)}, 'arms')
        real = []
        for w in ('10', str(low)):
            verdict, credit, passed, cpu = scores[w]
            require(type(passed) is bool and type(cpu) is int and cpu > 0 and
                    type(credit) is int and 0 <= credit <= 180, 'fields')
            require(verdict in ('content ok', 'content wrong', 'content not verifiable') and
                    passed == (credit == 180) == (verdict == 'content ok'), 'outcome')
            require(verdict != 'content wrong' or credit == 0, 'wrong credit')
            bad = block >= 0 and credit > (block*BITS+i)//8
            real.append(passed)
            c = summary.setdefault((seed, w), Counter())
            category = lab if lab in ('full', 'truth') else 'least'
            c[category] += passed
            c['abstain_'+category] += verdict == 'content not verifiable'
            c['bad_partial'] += bad and not passed
            c['cpu_ns'] += cpu
        if real[0] != real[1]:
            changes[lab == 'truth', real[0], real[1]] += 1
    require(len(set(wave.values())) == len(DB), 'reused wave')
    return summary, changes


if __name__ == '__main__':
    cc, rc = load(Path(sys.argv[1]))
    if sys.argv[2] == 'score':
        with open(sys.argv[3]) as stream:
            records, transitions = audit(rc, map(json.loads, stream))
        for key, record in records.items():
            print(key, dict(record))
        print('Transitions (true claim, before, after)', dict(transitions))
    else:
        for j in range(len(DB)):
            for row in measure(cc, rc, str(Path(sys.argv[2]).resolve()), j):
                print(json.dumps(row), flush=True)
