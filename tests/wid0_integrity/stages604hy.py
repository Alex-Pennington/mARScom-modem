# SPDX-License-Identifier: GPL-3.0-or-later
"""Trace Short word decisions in a temporary receiver. Truth stays in the scorer."""
import hashlib
import math
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from unittest.mock import patch

import kit604hs
import kit604ht
from screen604ht import parse
import views604hw

# Suffix, low SNR, offset, ppm, delay, gain, passband edges, draw order.
CASES = [(7, -3, 75, 20, .5, 6, 450, 2550, 1),
         (12, -3, -75, -20, 1, 6, 300, 2700, 2),
         (33, -5, -75, -20, 1, -6, 300, 2700, 1),
         (48, -3, -75, -20, 1, 6, 300, 2700, 2)]
# Payload bytes and zero-based damaged words (bit errors, number of proposals).
EXPECTED = {7: (56, {0: (15, 41)}), 12: (55, {8: (17, None)}),
            33: (52, {2: (20, None), 5: (23, None), 6: (20, 74)}),
            48: (17, {2: (20, None)})}


def build(path):
    original = kit604hs.instrument

    def stage(header, replace):
        original(header, replace)

        def before(key, text):
            replace(header, key, text + '\n' + key)

        before('// Deep fades can leave a valid Short block boundary',
               'const auto firstRef604 = refined;')
        before('// Test-only insertion after recovery', 'const auto recovered604 = refined;')
        before('if (weak_block && v != refined) break;', r'''
        if (flat604 && nsym == 40 && ip->input_bits == 40) {
            auto pack604 = [](const auto& bits) {
                unsigned long long w = 0;
                for (int j = 0; j < 40; ++j)
                    w = (w << 1) | bits[(j+34)%40];
                return w;
            };
            std::fprintf(stderr, "Stage %ld %.17g %d %d %d %d %010llx %010llx %010llx %010llx\n",
                (pos-in.start_sym)/(nsym*kWalshLen)-1, bq, int(alt_wins),
                int(weak_block), int(!pending.empty()),
                recovery_delay_measured ? recovery_delay : -1,
                pack604(v), pack604(firstRef604), pack604(recovered604), pack604(refined));
        }''')
        before('if (weak_block && (r.blocks_decoded == 0 || !pending.empty())) break;', r'''
        if (flat604 && weak_block && (r.blocks_decoded == 0 || !pending.empty()))
            std::fprintf(stderr,"Stop %ld weak\n",(pos-in.start_sym)/(nsym*kWalshLen));''')
        before('if (pos + (long)nsym * kWalshLen > in.max_sym)', r'''
        if (flat604 && pos + (long)nsym * kWalshLen > in.max_sym)
            std::fprintf(stderr,"Stop %ld input\n",(pos-in.start_sym)/(nsym*kWalshLen));''')
        before('int leader = -1;', r'''
        for (const auto& s : scores604)
            std::fprintf(stderr,"Scores %ld %.17g %.17g %.17g %.17g\n",
                (pos-in.start_sym)/(nsym*kWalshLen)-1,s[0],s[1],s[2],s[3]);''')
        # Recovery checks every emitted path and all one/two-bit neighbours
        # of the first eight entries. Preserve duplicates and original order.
        before('constexpr int shortlist = 8;', r'''
        if (flat604) for (const auto& pair : ranked) {
            unsigned long long w = 0;
            for (int j = 0; j < 40; ++j)
                w = (w << 1) | ((pair.second >> ((j+34)%40)) & 1);
            std::fprintf(stderr,"Rank %ld %010llx\n",(block-in.start_sym)/(40*kWalshLen),w);
        }''')

    with patch.object(kit604hs, 'instrument', stage):
        views604hw.build(path)


def inputs(cases):
    for key, low, hz, ppm, delay, gain, lo, hi, order in cases:
        for snr in (low, 8):
            args = [40126400 + key, 'short', snr, hz, ppm, delay, gain, lo, hi,
                    'dual', 'both', order]
            yield (key, snr), list(map(str, args))


def paired(exe, args, wave):
    run = subprocess.run([exe, *args, wave], text=True, capture_output=True,
                         check=True, timeout=220)
    digest = hashlib.sha256(wave.read_bytes()).digest()
    wave.unlink()
    return run.stdout, run.stderr, digest


def votes(log):
    return [s.split()[:6] for s in log.splitlines() if s.startswith('Joint ')]


def match(plain, traced):
    def stable(result):
        out, log, digest = result
        return digest, out.splitlines()[0], [a[:3] for a in parse(out)], [v[:5] for v in votes(log)]
    if stable(plain) != stable(traced):
        raise ValueError('instrumentation changed input, output or votes')
    # Workload prints phase to 17 digits, the research kit prints 12.
    for a, b in zip(votes(plain[1]), votes(traced[1])):
        if not math.isclose(float(a[5]), float(b[5]), rel_tol=6e-12):
            raise ValueError('phase gap changed')
    return traced[:2]


def inspect_word(log, i, truth):
    lines = [s.split() for s in log.splitlines() if s.split()[1] == str(i)]
    def rows(label):
        return [x[2:] for x in lines if x[0] == label]

    stage, = rows('Stage')
    quality = float(stage[0])
    alt, weak, pending, delay = map(int, stage[1:5])
    words = [int(x, 16) for x in stage[5:]]
    first, initial, stock, joint = words
    hd = lambda x: (x ^ truth).bit_count()
    result = dict(quality=round(quality, 5), errors=list(map(hd, words)))
    recovery = not weak and quality < .32 and alt
    if weak != (quality < .25):
        raise ValueError('inconsistent block flags')
    if recovery:
        result['delay'] = delay
    if recovery and delay:
        ranked = [int(x, 16) for x, in rows('Rank')]
        if len(ranked) != 1537 or initial not in ranked:
            raise ValueError('recovery list mismatch')
        result.update(route='recovery', best=min(map(hd, ranked)),
                      top8=min(map(hd, ranked[:8])))
    elif initial != stock or rows('Rank'):
        raise ValueError('unexpected recovery')
    elif weak or pending or first == stock:
        result['route'] = 'weak' if weak else 'pending' if pending else 'same'
    else:
        view = [(int(n), int(v, 16), int(a, 16), int(b, 16))
                for n, v, a, b in rows('View')]
        stats = views604hw.stats(view, truth)
        common = list(dict.fromkeys(a for _, _, a, b in view if a == b))
        scores = [tuple(map(float, row)) for row in rows('Scores')]
        vote, = rows('Joint')
        count, valid, changed = map(int, vote[:3])
        if count != len(common) or len(scores) != count:
            raise ValueError('proposal count mismatch')
        leaders, ranks, gaps = [], [], []
        for col in zip(*scores):
            if not all(map(math.isfinite, col)):
                raise ValueError('nonfinite score')
            order = sorted(range(count), key=col.__getitem__, reverse=True)
            leaders.append(common[order[0]])
            if truth in common:
                ranks.append(1 + order.index(common.index(truth)))
            if count > 1:
                gaps.append(col[order[0]] - col[order[1]])
        ok = len(leaders) == 4 and len(set(leaders)) == 1 and all(x > 1e-8 for x in gaps)
        if valid != ok or changed != (joint != stock) or joint != (leaders[0] if ok else stock):
            raise ValueError('vote not reproduced')
        result.update(route='joint', count=count, valid=valid, stats=stats,
                      leaders=list(map(hd, leaders)), ranks=ranks)
        return result
    if rows('Joint') or rows('View') or rows('Scores') or stock != joint:
        raise ValueError('unexpected vote')
    return result


def released(out, log):
    """Check zero-based order and reconstruct returned data without printing bytes."""
    arms = parse(out)
    state = arms[0][0]
    if arms[1][0] != state or state[:2] != [1, 1]:
        raise ValueError('receiver states')
    stages = [s.split() for s in log.splitlines() if s.startswith('Stage ')]
    blocks = state[4]
    if len(stages) < blocks or [int(s[1]) for s in stages] != list(range(len(stages))):
        raise ValueError('missing or duplicate stage')
    for idx, (_, data, _, _) in enumerate(arms):
        buf = b''.join(bytes.fromhex(s[9+idx]) for s in stages[:blocks])
        if state[2]:
            n = state[3] // 8
            if state[3] % 8 or buf[n:n+4] != bytes.fromhex('4b65a5b2'):
                raise ValueError('missing marker')
            buf = buf[:n]
        if buf != data:
            raise ValueError('unmatched receiver bytes')
    return bytes.fromhex(out.splitlines()[0]), arms, stages


def assess(key, snr, out, log):
    truth, arms, _ = released(out, log)
    n, damage = EXPECTED[key]
    errors = 0 if snr > 0 else sum(x[0] for x in damage.values())
    if len(truth) != n or any(a[2] != errors for a in arms) or arms[0][1] != arms[1][1]:
        raise ValueError('wrong paired outcome')
    for i, (bad, count) in damage.items():
        target = int.from_bytes(truth[5*i:5*i+5], 'big')
        info = inspect_word(log, i, target)
        if info['errors'][2:] != [0 if snr > 0 else bad]*2:
            raise ValueError('wrong word location')
        if snr < 0 and (info.get('count') != count or info.get('valid')):
            raise ValueError('different vote')
        print(key, snr, i, info)


def replay(cases, check):
    with TemporaryDirectory() as tmp:
        d = Path(tmp)
        kit604ht.build(d/'plain')
        build(d/'trace')
        for (key, snr), args in inputs(cases):
            plain = paired(d/'plain', args, d/'wave')
            check(key, snr, *match(plain, paired(d/'trace', args, d/'wave')))


if __name__ == '__main__':
    replay(CASES, assess)
