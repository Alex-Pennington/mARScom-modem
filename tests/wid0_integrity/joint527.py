# SPDX-License-Identifier: GPL-3.0-or-later
"""Selected-block counterfactuals. Addresses use diagnosis, words use the receiver.
Always compare against a byte-identical unedited capture before substitution."""
from itertools import combinations
from direct527 import probe, trials, run, baseline, audit525, change, os, Path, shutil, subprocess
from audit525 import read, passes
from admit527 import projected_list, profile, np

dest = Path('joint527')


def build():
    dest.mkdir(mode=0o700)
    for folder in ('m110d', 'channel'):
        shutil.copytree(probe/folder, dest/folder)
    shutil.copyfile(probe/'bench.cpp', dest/'bench.cpp')
    h = dest/'m110d/appd_walsh.h'
    key = '    if(best.second!=initial){'
    h.write_text(change(h.read_text(), key, r'''
    auto address=std::to_string(block);
    if(auto word=std::getenv(("EDIT527_"+address).c_str())){
        if(initial!=std::stoull(std::getenv(("CHECK527_"+address).c_str())))std::abort();
        std::vector<int> replacement(channels);
        for(int j=0;j<channels;j++)replacement[j]=(std::stoull(word)>>j)&1;
        std::fprintf(stderr,"changed %ld\n",block);
        return replacement;
    }
''' + key))
    subprocess.run(['g++', '-std=c++17', '-O2', '-static', '-ffp-contract=off', '-pthread',
                    f'-I{dest}', '-DM110D_WALSH_FING_THR=2.0', dest/'bench.cpp',
                    '-o', dest/'probe'], check=True)


def winner(z):
    words = np.union1d(*passes(z))
    extra, _ = projected_list(z)
    def best(w):
        scores = profile(z, w, z.y[1:2])[0]
        assert np.sum(scores == scores.max()) == 1
        return int(w[scores.argmax()])
    proposal = best(words)
    assert proposal == best(np.union1d(words, extra))
    return proposal


def challenge(seed, expected, indices):
    audit525.root = dest
    t, order, _, _ = list(trials('fresh'))[8]
    path = dest/str(seed)
    os.environ.update(PAYLOAD524=str(seed), NOISE526='5271003', OUT525=str(path),
                      SHIFT524='0', INDEX527='7')
    digest, (_, truth, [stock]), _ = run([*t[:-1], '0'], order, path, exe=baseline/'probe')
    assert digest.startswith(expected)
    def replay(arms, changes):
        for symbol, (before, after) in changes.items():
            os.environ[f'EDIT527_{symbol}'] = str(after)
            os.environ[f'CHECK527_{symbol}'] = str(before)
        try:
            d, (_, ref, rows), logs = run([*t[:-1], arms], order, path, True, dest/'probe')
        finally:
            for symbol in changes:
                for prefix in ('EDIT527_', 'CHECK527_'):
                    os.environ.pop(prefix+str(symbol))
        assert d == digest and ref == truth
        assert sorted(x for x in logs if x.startswith('changed ')) == sorted(f'changed {s}' for s in changes)
        return rows, logs
    rows, logs = replay('023', {})
    assert all(a[:5] == stock[:5] and a[-1] == stock[-1] for a in rows)
    print(seed, logs[:2], flush=True)
    proposals = {}
    for j in indices:
        z = read(seed, j)
        proposals[j] = (int(z.full[0]), (z.initial, winner(z)))
    os.environ['OUT525'] = str(dest/'shadow')
    for n in range(1, len(indices)+1):
        for subset in combinations(indices, n):
            [out], _ = replay('0', dict(proposals[j] for j in subset))
            errors = None
            if out[1:4] == stock[1:4] and len(out[-1]) == len(truth):
                errors = [(int(out[-1][j:j+10], 16)^int(truth[j:j+10], 16)).bit_count()
                          for j in range(0, len(truth), 10)]
            print(seed, subset, out[1:4], errors, flush=True)
    path.unlink()


if __name__ == '__main__':
    if not (dest/'probe').exists():
        build()
    challenge(5271201, 'c283a47a00e2213c', [7, 10])
    challenge(5271202, '7f79cdf518c8a89a', [7])
