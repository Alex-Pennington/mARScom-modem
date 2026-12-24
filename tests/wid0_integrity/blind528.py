# SPDX-License-Identifier: GPL-3.0-or-later
"""Blind scan of already delivered short WID 0 bursts. Private synthetic replay only."""
import os
import shutil
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace
from joint527 import dest as source, change, run, baseline, audit525, read, passes
from admit527 import projected_list, profile, np

work = Path('blind528')


def build():
    work.mkdir(mode=0o700)
    for folder in ('m110d', 'channel'):
        shutil.copytree(source/folder, work/folder)
    bench = (source/'bench.cpp').read_text()
    (work/'bench.cpp').write_text(change(bench, 'labels525=bits;', ''))
    h = work/'m110d/appd_walsh.h'
    code = h.read_text()
    a = code.index('            uint64_t reference=0;')
    b = code.index('            for(const auto* ll:', a)
    code = code[:a] + '            put(-1);\n' + code[b:]
    a = code.index('                if((pos-in.start_sym)')
    b = code.index('                alt_wins = aa > an;', a)
    code = code[:a] + r'''
                std::fprintf(stderr,"margin %ld %.17g\n",pos,aa-an);
''' + code[b:]
    a = code.index('        bool target527=')
    b = code.index('            if(expand524)', a)
    h.write_text(code[:a] + r'''
        if(!weak_block && ip->input_bits==40 && v!=refined && !in.path_delay()){
''' + code[b:])
    subprocess.run(['g++', '-std=c++17', '-O2', '-static', '-ffp-contract=off', '-pthread',
                    f'-I{work}', '-DM110D_WALSH_FING_THR=2.0', work/'bench.cpp',
                    '-o', work/'probe'], check=True)


def bits(word):
    return np.roll((int(word) >> np.arange(40)) & 1, 6)


def unpack(h):
    return np.unpackbits(np.frombuffer(bytes.fromhex(h), dtype='u1'))


def select(z, n, margin):
    first, refined = passes(z)
    extra, _ = projected_list(z)
    original = np.union1d(first, refined)
    extended = np.union1d(original, extra)
    score = profile(z, extended, z.y[1:2])[0]
    assert np.isfinite(score).all()

    def best(words):
        s = score[np.searchsorted(extended, words)]
        return int(words[s.argmax()]) if (s == s.max()).sum() == 1 else None

    a, b = best(original), best(extended)
    keep = (a is not None and a == b and a != z.initial and a in refined
            and a in extra and n > 0 and np.array_equal(bits(a)[n:], bits(z.initial)[n:]))
    print('scan', float(margin), n, z.initial, a, b, a in refined, a in extra, keep, flush=True)
    return a if keep else None


def check(t, order, seed, noise, selector=select):
    audit525.root = work
    assert not any(k.startswith(('EDIT527_', 'CHECK527_')) for k in os.environ)
    path = work/str(seed)
    os.environ.update(PAYLOAD524=str(seed), NOISE526=str(noise), OUT525=str(path), SHIFT524='0')
    digest, (_, label, [stock]), _ = run([*t[:-1], '0'], order, path, exe=baseline/'probe')
    print('input', seed, t[0], noise, t[8], digest[:16], stock[:6], flush=True)
    proposals = {}

    def replay(arms, subset=()):
        env = {}
        for i in subset:
            symbol, before, after, _, _ = proposals[i]
            env['EDIT527_'+str(symbol)] = str(after)
            env['CHECK527_'+str(symbol)] = str(before)
        os.environ.update(env)
        try:
            d, (_, _, rows), logs = run([*t[:-1], arms], order, path, True, work/'probe')
        finally:
            for k in env:
                os.environ.pop(k)
        assert digest == d
        assert sorted(line for line in logs if line.startswith('changed ')) == sorted(
            'changed '+str(proposals[i][0]) for i in subset)
        return rows, logs

    payload = unpack(stock[-1])
    if all(stock[:3]) and not stock[5] and stock[3] == len(payload):
        for f in work.glob(f'{seed}.*.[023]'):
            f.unlink()
        rows, logs = replay('023')
        assert all(a[:5] == stock[:5] and a[-1] == stock[-1] for a in rows)
        margins = {}
        for line in logs:
            if line.startswith('margin '):
                _, symbol, delta = line.split()
                margins.setdefault(int(symbol), []).append(float(delta))
        indices = sorted(int(p.name.split('.')[1]) for p in work.glob(f'{seed}.*.3'))
        assert len(indices) == rows[0][5]
        for i in indices:
            z = read(seed, i)
            symbol = int(z.full[0])
            assert z.truth == -1 and z.full[7] == 0
            margin = margins[symbol][0]
            assert margins[symbol] == [margin]*3
            chunk = payload[40*i:40*(i+1)]
            np.testing.assert_array_equal(chunk, bits(z.initial)[:len(chunk)])
            blind = SimpleNamespace(**{k: getattr(z, k) for k in
                ('bank', 'start', 'guard', 'y', 'initial', 'soft', 'ranked')})
            print('block', i, end=' ')
            word = selector(blind, len(chunk), margin)
            if word is not None:
                proposals[i] = symbol, z.initial, word, margin, len(chunk)

    os.environ['OUT525'] = str(work/f'shadow{seed}')
    arms = {}
    for alt in [True, False]:
        selected = tuple(i for i, p in proposals.items() if not alt or p[3] > 0)
        for cap in [True, False]:
            arms[('alt' if alt else 'any')+('1' if cap else 'N')] = (
                () if cap and len(selected) > 1 else selected)
    outputs = {(): stock}
    for subset in sorted(set(arms.values()) | {(i,) for i in proposals}):
        if not subset:
            continue
        expected = payload.copy()
        for i in subset:
            _, before, word, _, n = proposals[i]
            assert np.array_equal(bits(before)[n:], bits(word)[n:])
            expected[40*i:40*i+n] = bits(word)[:n]
        [out], _ = replay('0', subset)
        valid = out[:5] == stock[:5] and out[-1] == np.packbits(expected).tobytes().hex()
        outputs[subset] = out if valid else stock
        print('attempt', subset, 'applied' if valid else 'veto', flush=True)
    path.unlink()
    # Labels enter the audit only after all four decisions and actual replays.
    def errors(a):
        if not a[2]:
            return 'M'
        if not a[1] or t[8] == 'null' or a[3] != len(label)*4 or len(a[-1]) != len(label):
            return 'W'
        e = unpack(label) ^ unpack(a[-1])
        return [int(e[j:j+40].sum()) for j in range(0, len(e), 40)]
    print('decision', seed, arms, {k: errors(a) for k, a in outputs.items()}, flush=True)
    return arms, outputs


def cases(group):
    t = [5270801, -3, 75, 20, 1, 0, 450, 2550, 'single', '10']
    if group == 'check':
        for seed, noise in [(5271201, 5271003), (5271202, 5271003), (5270901, 5270801),
                            (5270902, 5270801), (5270904, 5271004), (5271203, 5271303),
                            (5271204, 5271304), (5270801, 5270801), (5270903, 5271003)]:
            yield t, 1, seed, noise
    elif group == 'fresh':
        for j in range(2):
            yield t, 1, 5280101+j, 5271003
        for j in range(4):
            yield t, 1, 5280201+j, 5280301+j
        for j, mode in enumerate(['single', 'single', 'dual', 'dual', 'null', 'null']):
            sign = (-1)**j
            # The null fixture replaces the full audio with stream 1 of the channel seed.
            noise = 5280401+j if mode == 'null' else 5280601+j
            yield [5280401+j, -3, sign*75, sign*20, 1, 0, 450, 2550, mode, '10'], 1, 5280501+j, noise
    else:
        raise ValueError(group)


if __name__ == '__main__':
    if not (work/'probe').exists():
        build()
    for args in cases(sys.argv[1]):
        check(*args)
