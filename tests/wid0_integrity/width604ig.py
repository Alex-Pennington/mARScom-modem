# SPDX-License-Identifier: GPL-3.0-or-later
"""Expand training labels only in an observer, leaving the production list intact."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import kit604hs
import midpoint604if as mid

ib = mid.ib


def build(dest):
    base = kit604hs.build

    def finish(path):
        current = kit604hs.instrument

        def wide(header, replace):
            current(header, replace)
            src = header.read_text()
            begin = src.index('template<class Visit>\ninline void walsh_visit_paths')
            end = src.index('inline std::vector<int> walsh_recover', begin)
            native = src[begin:end]
            assert native.count('width = 24') == 1
            extra = native.replace('walsh_visit_paths', 'observe604wide').replace(
                'width = 24', 'width = 48')
            replace(header, native, native+extra)
            key = 'if (visits604 != 1536)'
            replace(header, key, r'''
    int wide604 = 0;
    observe604wide(origX604, origY604, code, [&](const auto& training) {
        auto packWide = [](const auto& bits) {
            unsigned long long w = 0;
            for (int j = 0; j < 40; ++j)
                w = (w << 1) | bits[(j+34)%40];
            return w;
        };
        int rank = wide604++ % 48;
        std::fprintf(stderr,"Wide %ld %d %010llx",
            (pos-in.start_sym)/(nsym*kWalshLen)-1,wide604,packWide(training));
        if (rank >= 24)
            std::fprintf(stderr," %010llx %010llx %010llx",
                packWide(replay604(training,corr)),packWide(replay604(training,raw604)),
                packWide(replay604(training,mid604)));
        std::fputc('\n',stderr);
    });
    if (wide604 != 3072) throw std::logic_error("wide path count");
    ''' + key)
        with patch.object(kit604hs, 'instrument', wide):
            base(path)
    with patch.object(kit604hs, 'build', finish):
        mid.build(dest)


def split(paths, wide):
    if (len(paths) != 1536 or len(wide) != 3072 or
            len(set(r[1] for r in wide)) != 3072):
        raise ValueError('incomplete or duplicate paths')
    added = []
    for j, (n, w, *values) in enumerate(wide):
        state, rank = divmod(j, 48)
        if n != j+1 or w >> 34 != state:
            raise ValueError('wide order')
        if rank < 24:
            k = state*24 + rank
            if values or paths[k][:2] != (k+1, w):
                raise ValueError('native prefix changed')
        else:
            if len(values) != 3:
                raise ValueError('expected three views')
            added.append((w, *values))
    return added


def counts(rows, truth):
    groups = [[], [], [], []]
    for w, a, b, c in rows:
        for group, ok in zip(groups, (a == truth, b == truth, c == truth, a == b == truth)):
            if ok:
                group.append(w >> 34)
    return [(len(x), len(set(x))) for x in groups]


ADDED = {(40126412, 8): (0, 0, 0, 0, 0),
         (40126433, 2): (1013, 1046, 1062, 951, 64),
         (40126433, 5): (85, 54, 69, 35, 32),
         (4808118, 3): (467, 1535, 1529, 467, 64),
         (4909261, 4): (400, 635, 609, 319, 64)}


def report(seed, out, trace):
    ref = bytes.fromhex(out.splitlines()[0])
    results = {}
    for i in ib.EXPECTED[seed]:
        rows = [s.split() for s in trace.splitlines() if s.split()[1] == str(i)]
        def read(label):
            return [(int(f[2]), *(int(w, 16) for w in f[3:])) for f in rows if f[0] == label]
        paths, halves = read('View'), read('Half')
        extras = split(paths, read('Wide'))
        if [n for n, _ in halves] != list(range(1, 1537)):
            raise ValueError('unmatched midpoint')
        original = [(v, a, b, c) for (_, v, a, b), (_, c) in zip(paths, halves)]
        word = ref[5*i:5*i+5]
        if len(word) != 5:
            raise ValueError('incomplete payload word')
        truth = int.from_bytes(word, 'big')
        results[i] = [counts(group, truth) for group in (original, extras, original+extras)]
        _, added, combined = results[i]
        if (*[x for x, _ in added], combined[-1][1]) != ADDED[seed, i]:
            raise ValueError('different added coverage')
        print(seed, i, results[i])
    return results


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        d = Path(tmp)
        build(d/'trace')
        for args in ib.inputs():
            seed = int(args[0])
            if seed in mid.SEEDS:
                out, log, _ = ib.hy.paired(d/'trace', args, d/'wave')
                ib.assess(seed, out, log)
                mid.report(seed, out, log)
                report(seed, out, log)
