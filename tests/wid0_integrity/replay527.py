# SPDX-License-Identifier: GPL-3.0-or-later
"""One-call disagreement study in private scratch after agree526 and capture525.
The replay changes one word at the matched recovery call before parsing EOM."""
from pathlib import Path
import os
import shutil
import subprocess
import sys
import numpy as np
from agree526 import dest as baseline
from route526 import setup, change, pre, choose, run
from audit525 import matrix, validate, read, root
from admit527 import projected_list, profile

dest = Path('replay527')
hook = r'''
    if(std::getenv("WORD527") && block==std::stol(std::getenv("SYMBOL527"))){
        if(initial!=std::stoull(std::getenv("INITIAL527")) ||
           best.second!=std::stoull(std::getenv("STOCK527")))std::abort();
        uint64_t w=std::stoull(std::getenv("WORD527"));
        std::fprintf(stderr,"matched527\n");
        std::vector<int> proposal(channels);
        for(int j=0;j<channels;j++)proposal[j]=(w>>j)&1;
        return proposal;
    }
'''


def build():
    dest.mkdir(mode=0o700)
    for folder in ('m110d', 'channel'):
        shutil.copytree(baseline/folder, dest/folder)
    shutil.copyfile(baseline/'bench.cpp', dest/'bench.cpp')
    h = dest/'m110d/appd_walsh.h'
    key = '    if(profile526){'
    h.write_text(change(h.read_text(), key, hook+key))
    subprocess.run(['g++', '-std=c++17', '-O2', '-static', '-ffp-contract=off', '-pthread',
                    f'-I{dest}', '-DM110D_WALSH_FING_THR=2.0', dest/'bench.cpp',
                    '-o', dest/'probe'], check=True)


def propose(z, first):
    # Only receiver observations, native words and templates are visible here.
    if z.initial in first:
        if validate(z, matrix(z, z.initial), 2).sum() < validate(z, matrix(z, z.stock), 2).sum():
            return z.initial, 'retain'
        return z.stock, 'stock'
    extra, _ = projected_list(z)
    words = np.unique(np.concatenate([z.ranked[:, 0].astype(np.int64), extra]))
    scores = profile(z, words, z.y[1:2])[0]
    best = words[scores.argmax()]
    if (np.sum(scores == scores.max()) == 1 and best in extra[::24]
            and best not in z.ranked[:, 0]):
        return int(best), 'project'
    return z.stock, 'stock'


def check(t, order, seed, noise):
    from audit525 import passes
    path = pre/str(seed)
    os.environ.pop('WORD527', None)
    os.environ.update(PAYLOAD524=str(seed), NOISE526=str(noise), SHIFT524='0')
    digest, (_, truth, [stock]), _ = run([*t[:-1], '0'], order, path, exe=baseline/'probe')

    def replay(arms, exe):
        d, (_, label, output), lines = run([*t[:-1], arms], order, path, True, exe)
        assert d == digest and label == truth
        return output, lines

    replay('1', pre/'probe')
    route, shift = choose(seed)
    os.environ['SHIFT524'] = str(shift)
    arm = '4' if route == 'direct' else '3'
    [raw], logs = replay(arm, baseline/'probe')
    flags = [int(line.split()[1]) for line in logs if line.startswith('agree ')]
    if arm == '4':
        assert len(flags) == raw[5]
    old = raw if all(flags) and raw[2:4] == stock[2:4] else stock
    final = old
    reason = 'prior'
    if arm == '4' and flags == [0] and stock[5] == 1:
        os.environ['OUT525'] = str(root/str(seed))
        captures, _ = replay('023', root/'probe')
        assert captures[0] == stock
        files = list(root.glob(f'{seed}.*.3'))
        assert len(files) == 1
        z = read(seed, int(files[0].name.split('.')[1]))
        first = passes(z)[0]
        # Strip labels for the decision. Check the lock again inside the receiver.
        from types import SimpleNamespace
        blind = SimpleNamespace(**{k: getattr(z, k) for k in
                                ('bank', 'start', 'guard', 'y', 'initial', 'stock', 'ranked')})
        selected, reason = propose(blind, first)
        if selected != z.stock:
            os.environ.update(WORD527=str(selected), SYMBOL527=str(int(z.full[0])),
                              INITIAL527=str(z.initial), STOCK527=str(z.stock))
            [edited], events = replay('0', dest/'probe')
            assert events.count('matched527') == 1
            if edited[2:4] == stock[2:4] and edited[5] == 1:
                final = edited
            else:
                reason += '-reverted'
    path.unlink()

    def errors(row):
        if not row[2]:
            return 'M'
        if not row[1] or row[3] != len(truth)*4 or len(row[-1]) != len(truth) or t[8] == 'null':
            return 'W'
        return [(int(row[-1][i:i+10], 16) ^ int(truth[i:i+10], 16)).bit_count()
                for i in range(0, len(truth), 10)]

    print(seed, t[0], noise, digest[:16], route, flags, reason, 'stock prior final',
          errors(stock), errors(old), errors(final), flush=True)


def trials(group):
    if group == 'check':
        for seed, noise in [(5270201, 5270301), (5270203, 5270303), (4701030, 4701030),
                            (5260101, 4701030), (5260301, 5260401)]:
            yield *setup(4701030), seed, noise
    elif group == 'fresh':
        for j in range(4):
            yield *setup(4701030), 5270501+j, 5270301 if j % 2 == 0 else 5270303
        for j in range(4):
            yield *setup(4701030), 5270601+j, 5270701+j
        for j, mode in enumerate(['single', 'dual', 'null']):
            seed = 5270801+j
            sign = 1 if j % 2 == 0 else -1
            yield [seed, -3, 75*sign, 20*sign, 1, 0, 450, 2550, mode, '10'], 1, seed, seed
    else:
        raise ValueError(group)


if __name__ == '__main__':
    if not (dest/'probe').exists():
        build()
    for args in trials(sys.argv[1]):
        check(*args)
