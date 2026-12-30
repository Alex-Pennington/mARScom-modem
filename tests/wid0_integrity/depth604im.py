# SPDX-License-Identifier: GPL-3.0-or-later
"""Bound paired output-list coverage on the original training labels. No selection."""
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from unittest.mock import patch

import access604ib as ib
import kit604hs

SEEDS = (40126412, 40126433, 4803671, 4909157)

TRACE = r'''
        if (s1.size()!=40 || s2.size()!=40) throw std::logic_error("Short only");
        unsigned long long tag604 = 0;
        for (int k=0; k<40; ++k) tag604 = (tag604<<1) | v[(k+34)%40];
        std::fprintf(stderr, "Soft %ld %d %d %010llx",
            (pos-in.start_sym)/(nsym*kWalshLen)-1, visit, view, tag604);
        for (int k=0; k<40; ++k) std::fprintf(stderr, " %a %a",s1[k],s2[k]);
        std::fputc('\n',stderr);
        '''


def build(dest):
    base = kit604hs.build

    def finish(path):
        current = kit604hs.instrument

        def capture(header, replace):
            current(header, replace)
            src = header.read_text()
            start = src.index('auto replay604 =')
            end = src.index('std::vector<std::vector<int>> shared604;', start)
            original = src[start:end]
            sig = 'const auto& corr)'
            if original.count(sig) != 1 or original.count('return refined;') != 1:
                raise ValueError('unexpected rescore block')
            modified = original.replace(sig, 'const auto& corr, int visit, int view)')
            replace(header, original, modified.replace('return refined;', TRACE+'return refined;'))
            for view, name in enumerate(('corr', 'raw604')):
                replace(header, f'replay604(training, {name})',
                        f'replay604(training, {name}, visits604, {view})')
        with patch.object(kit604hs, 'instrument', capture):
            base(path)
    with patch.object(kit604hs, 'build', finish):
        ib.build(dest)


def integers(values):
    # All denominators are powers of two, so the maximum is a common multiple.
    pairs = [x.as_integer_ratio() for x in values]
    scale = max(d for _, d in pairs)
    nums = [p*(scale//d) for p, d in pairs]
    if any(abs(v).bit_length() > 115 for v in nums):
        raise ValueError('scale exceeds scorer range')
    return nums


def compile_audit(exe):
    subprocess.run(['g++', '-std=c++17', '-O3', '-Wall', '-Wextra',
                    Path(__file__).with_suffix('.cpp'), '-o', exe], check=True)


def rank(exe, cases):
    lines = []
    for truth, winner, values in cases:
        if len(values) % 2 or not 12 <= len(values) <= 80:
            raise ValueError('invalid symbol count')
        lines.append(' '.join(map(str, [len(values)//2, truth, winner, *integers(values)])))
    p = subprocess.run([exe], text=True, input='\n'.join(lines)+'\n', check=True,
                       capture_output=True, timeout=180)
    results = [tuple(map(int, line.split())) for line in p.stdout.splitlines()]
    if len(results) != len(lines):
        raise ValueError('incomplete rank response')
    for better, equal in results:
        if (better, equal) != (256, -1) and not (0 <= better < 256 and 1 <= equal <= 257):
            raise ValueError('invalid rank response')
    return results


def observations(lines, word):
    if len(lines) != 3*1536:
        raise ValueError('incomplete paired observations')
    seen = set()
    for i in range(1536):
        a, b, v = lines[3*i:3*i+3]
        if (len(v) != 6 or v[:3] != ['View', str(word), str(i+1)] or
                int(v[3], 16) >> 34 != i//24 or int(v[3], 16) in seen):
            raise ValueError('missing or duplicate training label')
        seen.add(int(v[3], 16))
        for k, row in enumerate((a, b)):
            if len(row) != 85 or row[:5] != ['Soft', str(word), str(i+1), str(k), v[3]]:
                raise ValueError('unmatched soft scores')
            yield int(v[4+k], 16), list(map(float.fromhex, row[5:]))


def audit(exe, seed, out, log):
    original = '\n'.join(s for s in log.splitlines() if not s.startswith('Soft '))
    ib.assess(seed, out, original)
    ref = bytes.fromhex(out.splitlines()[0])
    rows = [s.split() for s in log.splitlines() if s.startswith(('Soft ', 'View '))]
    if {int(v[1]) for v in rows} != set(ib.EXPECTED[seed]):
        raise ValueError('unexpected changed word')
    for word in ib.EXPECTED[seed]:
        payload = ref[5*word:5*word+5]
        if len(payload) != 5:
            raise ValueError('partial word')
        truth = int.from_bytes(payload, 'big')
        obs = list(observations([s for s in rows if int(s[1]) == word], word))
        result = rank(exe, ((truth, winner, soft) for winner, soft in obs))
        for (winner, _), (better, equal) in zip(obs, result, strict=True):
            if (winner == truth and better != 0) or (winner != truth and not better and equal == 1):
                raise ValueError('inconsistent first choice')
        yield word, result


def profile(results):
    if len(results) != 3072:
        raise ValueError('incomplete view pair')
    # Include every tie at the target score in the required depth.
    worst = [i+t if i < 256 else 257 for i, t in results]
    a, b = worst[::2], worst[1::2]
    joint = [max(u, v) for u, v in zip(a, b)]
    def coverage(ranks):
        return tuple(sum(r <= k for r in ranks) for k in (1, 24, 256))
    return coverage(a), coverage(b), coverage(joint), sum(t > 1 for i, t in results)


EXPECTED = {
    (40126412, 8): ((0, 0, 0), (1, 17, 153), (0, 0, 0), 0),
    (40126433, 2): ((1038, 1484, 1534), (1068, 1500, 1533), (976, 1480, 1533), 0),
    (40126433, 5): ((82, 555, 962), (46, 559, 1000), (34, 478, 906), 0),
    (4803671, 6): ((1076, 1461, 1520), (1129, 1482, 1528), (1072, 1461, 1520), 0),
    (4909157, 3): ((369, 1102, 1479), (858, 1408, 1519), (352, 1097, 1475), 0)}


def report(seed, word, results):
    found = profile(results)
    if found != EXPECTED[seed, word]:
        raise ValueError('coverage changed')
    if seed == 40126412 and any(i != 256 for i, _ in results[::2]):
        raise ValueError('compensated rank bound failed')
    print('Depth', seed, word, found)


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        compile_audit(root/'ranks')
        build(root/'trace')
        waves = set()
        seen = set()
        for args in ib.inputs():
            seed = int(args[0])
            if seed not in SEEDS:
                continue
            if seed in seen:
                raise ValueError('duplicate fixture')
            seen.add(seed)
            out, log, digest = ib.hy.paired(root/'trace', args, root/'wave')
            waves.add(digest)
            for word, results in audit(root/'ranks', seed, out, log):
                report(seed, word, results)
        if seen != set(SEEDS) or len(waves) != len(SEEDS):
            raise ValueError('incomplete or repeated signals')
