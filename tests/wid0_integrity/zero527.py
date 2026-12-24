# SPDX-License-Identifier: GPL-3.0-or-later
"""One direct correction on an existing delivery without native recovery.
Only the instrumented synthetic probe can take this path."""
from pathlib import Path
import os
import shutil
import subprocess
import sys
from types import SimpleNamespace
import numpy as np
from direct527 import probe, change, baseline, run, audit525, trials
from audit525 import read, passes
from admit527 import projected_list, profile

work = Path('zero527')


def build():
    work.mkdir(mode=0o700)
    for folder in ('m110d', 'channel'):
        shutil.copytree(probe/folder, work/folder)
    shutil.copyfile(probe/'bench.cpp', work/'bench.cpp')
    h = work/'m110d/appd_walsh.h'
    code = h.read_text()
    start = code.index('        bool target527=')
    end = code.index('            if(expand524)', start)
    code = code[:start] + r'''
        if(!weak_block && alt_wins && ip->input_bits==40 && v!=refined && !in.path_delay()){
''' + code[end:]
    key = '        if(!delay)return 0.;'
    assert key in code
    code = change(code, '    if(best.second!=initial){', r'''
    if(std::getenv("SELECT527") && block==std::stol(std::getenv("SELECT527"))){
        if(initial!=std::stoull(std::getenv("BEFORE527")))std::abort();
        uint64_t word=std::stoull(std::getenv("AFTER527"));
        std::vector<int> bits(channels);
        for(int j=0;j<channels;j++)bits[j]=(word>>j)&1;
        std::fprintf(stderr,"changed527\n");
        return bits;
    }
    if(best.second!=initial){''')
    h.write_text(code)
    subprocess.run(['g++', '-std=c++17', '-O2', '-static', '-ffp-contract=off', '-pthread',
                    f'-I{work}', '-DM110D_WALSH_FING_THR=2.0', work/'bench.cpp',
                    '-o', work/'probe'], check=True)


def select(z):
    first, second = passes(z)
    w = np.union1d(first, second)
    scores = profile(z, w, z.y[1:2])[0]
    winner = int(w[scores.argmax()])
    if winner == z.initial or winner not in first or winner not in second:
        return None
    if np.sum(scores == scores.max()) != 1:
        return None
    extra, _ = projected_list(z)
    if winner in extra[::24]:
        return int(z.full[0]), z.initial, winner
    return None


def check(t, order, seed, noise):
    audit525.root = work
    path = work/str(seed)
    os.environ.pop('SELECT527', None)
    os.environ.update(PAYLOAD524=str(seed), NOISE526=str(noise), OUT525=str(path),
                      INDEX527='-1', SHIFT524='0')
    digest, (_, truth, [stock]), _ = run([*t[:-1], '0'], order, path, exe=baseline/'probe')
    if seed == 5270801:
        assert digest.startswith('7a7e407847301afc')
    def replay(arms):
        d, (_, ref, rows), logs = run([*t[:-1], arms], order, path, True, work/'probe')
        assert d == digest and ref == truth
        return rows, logs
    final = stock
    changes = []
    eligible = 0
    status = 'inactive'
    if stock[1] and stock[2] and not stock[5]:
        for saved in work.glob(f'{seed}.*.[023]'):
            saved.unlink()
        rows, _ = replay('023')
        assert all(row[:5] == stock[:5] and row[-1] == stock[-1] for row in rows)
        for trace in sorted(work.glob(f'{seed}.*.3')):
            z = read(seed, int(trace.name.split('.')[1]))
            assert z.full[7] == 0
            eligible += 1
            blind = SimpleNamespace(**{name: getattr(z, name) for name in
                ('bank', 'start', 'guard', 'y', 'initial', 'soft', 'ranked', 'full')})
            # Only the block location is needed from the trace header.
            blind.full = blind.full[:1]
            choice = select(blind)
            if choice is not None:
                changes.append(choice)
        assert eligible == rows[0][5]
        if len(changes) == 1:
            symbol, before, after = changes[0]
            os.environ.update(SELECT527=str(symbol), BEFORE527=str(before), AFTER527=str(after))
            [edited], logs = replay('0')
            assert logs.count('changed527') == 1
            status = 'reverted'
            if edited[1:4] == stock[1:4]:
                final = edited
                status = 'applied'
    path.unlink()

    def errors(row):
        if not row[2]:
            return 'M'
        if t[8] == 'null' or not row[1] or row[3] != 4*len(truth) or len(row[-1]) != len(truth):
            return 'W'
        return [(int(row[-1][j:j+10], 16)^int(truth[j:j+10], 16)).bit_count()
                for j in range(0, len(truth), 10)]
    print(seed, t[0], noise, t[8], digest[:16], 'EOM', stock[3], final[3],
          'native, eligible, proposals', stock[5], eligible, len(changes), status,
          errors(stock), errors(final), flush=True)


if __name__ == '__main__':
    if not (work/'probe').exists():
        build()
    t, order, seed, noise = list(trials('fresh'))[8]
    if sys.argv[1] == 'check':
        check(t, order, seed, noise)
    elif sys.argv[1] == 'fresh':
        for j in range(4):
            check(t, order, 5270901+j, noise if j < 2 else 5271001+j)
        for j, mode in enumerate(['single', 'dual', 'null']):
            s = 5271101+j
            check([s, -3, 75, 20, 1, 0, 450, 2550, mode, '10'], 1, s, s)
    else:
        raise ValueError(sys.argv[1])
