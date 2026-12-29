# SPDX-License-Identifier: GPL-3.0-or-later
"""Separate initial list and local expansion on the 603d positive ramp."""
from collections import defaultdict
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

import numpy as np
import ramp603b as ramp


def instrument(out):
    src = out/'source'
    header = src/'m110d/appd_walsh.h'
    once = ramp.timing.b.once
    marker = '    auto best = ranked.front();'
    s = once(header.read_text(), marker, marker+r'''
    auto log603e = [&](int parent, double value, uint64_t word) {
        if (std::getenv("SINDRI_RANK603"))
            std::fprintf(stderr,"L603 %ld %d %.17g %010llx\n",
                         block,parent,value,(unsigned long long)word);
    };
    for (auto entry : ranked) log603e(-1,entry.first,entry.second);''')
    for var in ('one', 'two'):
        target = f'best = std::max(best, std::make_pair(score({var}), {var}));'
        s = once(s, target, '{ const double value = score('+var+'); log603e(i,value,'+var+
                 '); best = std::max(best, std::make_pair(value, '+var+')); }')
    header.write_text(s)
    subprocess.run(['g++', '-std=c++17', '-O2', '-ffp-contract=off', '-pthread',
                    '-DM110D_WALSH_FING_THR=2.0', '-I'+str(src), src/'probe.cpp',
                    '-o', out/'rank'], check=True)


def pack(bits):
    return sum(int(v) << i for i, v in enumerate(np.roll(bits, -6)))


def analyze(trace, bits, delivered):
    lists, calls = defaultdict(list), {}
    stages = ramp.timing.prev.parse(trace)[2]
    for line in trace.splitlines():
        f = line.split()
        if line.startswith('Q603 '):
            calls[f[2]] = int(f[1])
        elif line.startswith('L603 '):
            lists[f[1]].append((int(f[2]), float(f[3]), int(f[4], 16)))
        elif line.startswith('V603 '):
            j = calls[f[1]]
            if j >= 6:
                continue
            ref = pack(bits[40*j:40*j+40])
            first, original, final = [pack(list(v)) for v in stages[j]['bits']]
            assert [original, final] == [int(v, 16) for v in f[4:6]]
            assert final == pack(delivered[40*j:40*j+40])
            rows = lists[f[1]]
            ranked = [(v, w) for i, v, w in rows if i == -1]
            assert len(ranked) == int(f[9]) == 1537 and ranked == sorted(ranked, reverse=True)
            initial_score = float(f[6])
            rank = ranked.index((initial_score, original))
            by_word = {}
            for i, v, w in rows:
                assert by_word.setdefault(w, v) == v
            layers = [ranked]
            for distance in (1, 2):
                group = [(v, w) for i, v, w in rows if i >= 0 and
                         (ranked[i][1] ^ w).bit_count() == distance]
                assert len(group) == 8*(40 if distance == 1 else 780)
                layers.append(group)
            pool = []
            counts = []
            for layer in layers:
                pool.extend(layer)
                best, word = max(pool)
                counts.append(((word ^ ref).bit_count(), round(best-initial_score, 9),
                               len({w for v, w in pool if v > initial_score})))
            if original != ref:
                print('nearest word errors by layer', [min((w ^ ref).bit_count() for _, w in layer)
                                                       for layer in layers],
                      'unique words', len(by_word), 'truth in pool', ref in by_word)
            assert max(pool) == (float(f[7]), final)
            ancestors = [(i, (ranked[i][1] ^ ref).bit_count(), (ranked[i][1] ^ final).bit_count())
                         for i, _, w in rows if i >= 0 and w == final]
            print('word', j, 'first/refined', (first ^ ref).bit_count(),
                  (original ^ ref).bit_count(), 'initial rank', rank+1, 'layers', counts,
                  'parents (zero-based, errors, flips)', ancestors)
    return sorted(calls.values())


def run(out, seed, sign):
    with TemporaryDirectory(dir=out) as temp:
        work = Path(temp)
        bits, base, noise, start = ramp.fixture(out, work, seed)
        wave = work/'wave'
        y = ramp.fourier(base, ramp.delay(len(base), start, sign))[0] if sign else base
        (y+noise).tofile(wave)
        flags = dict(SINDRI_CARRY595='1', SINDRI_CARRY_FRESH595='1', SINDRI_REC603='1')
        tr = ramp.invoke(out/'rank', wave, **flags, SINDRI_RANK603='1')
        assert tr.stdout == ramp.invoke(out/'plain', wave).stdout
        got = ramp.timing.b.parse_result(tr.stdout)
        print(seed, sign, got[:5])
        if got[:5] != [1, 1, 1, 240, 7]:
            assert not got[2] and seed != 29120103
            return
        delivered = np.unpackbits(np.frombuffer(bytes.fromhex(got[-1]), dtype=np.uint8))
        calls = analyze(tr.stderr, bits, delivered)
        print('delivery errors', (bits != delivered).sum(), 'calls', calls, flush=True)
        if seed == 29120103:
            assert calls == [1, 2] and np.flatnonzero(bits != delivered).tolist() == [80,109,111,113,117]


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        out = Path(tmp)
        ramp.build(Path(__file__).resolve().parents[2], out)
        instrument(out)
        run(out, 29120103, 1)
        for seed in (29120105, 29120106):
            for sign in (0, 1):
                run(out, seed, sign)
