# SPDX-License-Identifier: GPL-3.0-or-later
"""Offline falsification of a same-state exception to agree526.
All decisions use receiver observations only. Use a separate scratch directory."""
from pathlib import Path
import os
import shutil
import subprocess
import sys
from agree526 import dest as source
from route526 import setup, change, pre, choose, run

dest = Path('rivals527')
selection = r'''
        std::set<uint64_t> refined, leaders;
        int pathIndex=0;
        walsh_visit_paths(ref1,ref2,code,[&](const auto& bits){
            uint64_t word=pack(bits);
            if(pathIndex++ % 24 == 0)leaders.insert(word);
            refined.insert(word);
        });
        if(pathIndex!=64*24 || leaders.size()!=64)std::abort();
        bool agreed=!tie && leaders.count(winner);
        bool exception=false;
        std::sort(fits.rbegin(),fits.rend());
        fits.erase(std::unique(fits.begin(),fits.end()),fits.end());
        if(fits.size()<=shortlist)std::abort();
        // The last six bits determine the starting state up to bit reversal.
        // Require multiple higher-ranked nonleaders, all in one refined state.
        int pos=0;
        while(pos<shortlist && !leaders.count(fits[pos].second))++pos;
        if(!tie && pos>=2 && pos<shortlist && fits[pos].first>fits[pos+1].first){
            auto state=fits[0].second>>34;
            exception=(fits[pos].second>>34)!=state;
            for(int j=0;j<pos;j++){
                auto rival=fits[j].second;
                if((rival>>34)!=state || !refined.count(rival))exception=false;
            }
            if(exception){
                winner=fits[pos].second;
                high=fits[pos].first;
            }
        }
        std::fprintf(stderr,"route527 %d %d %d\n",int(agreed),int(exception),pos);
'''


def build():
    dest.mkdir(mode=0o700)
    for folder in ('m110d', 'channel'):
        shutil.copytree(source / folder, dest / folder)
    shutil.copyfile(source / 'bench.cpp', dest / 'bench.cpp')
    header = dest / 'm110d/appd_walsh.h'
    code = change(header.read_text(), '        double high=-1;',
                  '        std::vector<std::pair<double,uint64_t>> fits;\n        double high=-1;')
    code = change(code, '            if(v>high){',
                  '            fits.emplace_back(v,item.second);\n            if(v>high){')
    start = code.index('        int i526=0;')
    end = code.index('        if(tie)winner=initial;', start)
    header.write_text(code[:start] + selection + code[end:])
    subprocess.run(['g++', '-std=c++17', '-O2', '-static', '-ffp-contract=off', '-pthread',
                    f'-I{dest}', '-DM110D_WALSH_FING_THR=2.0', dest/'bench.cpp',
                    '-o', dest/'probe'], check=True)


def check(t, order, seed, noise):
    path = pre / str(seed)
    os.environ.update(PAYLOAD524=str(seed), NOISE526=str(noise), SHIFT524='0')
    exe = dest / 'probe'
    digest, (_, truth, [stock]), _ = run([*t[:-1], '0'], order, path, exe=exe)
    other, (_, label, _), _ = run([*t[:-1], '1'], order, path, True, pre/'probe')
    route, shift = choose(seed)
    arm = '4' if route == 'direct' else '3'
    os.environ['SHIFT524'] = str(shift)
    last, (_, ref, [test]), logs = run([*t[:-1], arm], order, path, True, exe)
    assert digest == other == last and truth == label == ref
    votes = [tuple(map(int, line.split()[1:])) for line in logs if line.startswith('route527 ')]
    if arm == '4':
        assert test[5] == len(votes)
    accepted = all(a or b for a, b, _ in votes)
    same_end = test[2:4] == stock[2:4]
    final = test if accepted and same_end else stock
    # A changed block may alter later triggers. Replay the prior arm on every exception.
    old = final
    if any(b for _, b, _ in votes):
        old_hash, (_, old_ref, [raw]), old_logs = run([*t[:-1], arm], order, path, True, source/'probe')
        assert old_hash == digest and old_ref == truth
        flags = [int(line.split()[1]) for line in old_logs if line.startswith('agree ')]
        assert len(flags) == raw[5]
        old = raw if all(flags) and raw[2:4] == stock[2:4] else stock
    path.unlink()

    def errors(row):
        if not row[2]:
            return 'M'
        if not row[1] or row[3] != len(truth)*4 or len(row[-1]) != len(truth) or t[8] == 'null':
            return 'W'
        return [(int(row[-1][i:i+10], 16) ^ int(truth[i:i+10], 16)).bit_count()
                for i in range(0, len(truth), 10)]

    print(seed, t[0], noise, t[8], digest[:16], route, votes, 'stock old final',
          errors(stock), errors(old), errors(final), 'calls', test[5], 'same_end', same_end, flush=True)


def trials(group):
    if group == 'challenge':
        for seed, noise in [(5260301, 5260401), (5260101, 4701030), (4701030, 4701030)]:
            yield *setup(4701030), seed, noise
    elif group == 'fresh':
        for j in range(4):
            yield *setup(4701030), 5270101+j, 4701030
        for j in range(4):
            yield *setup(4701030 if j % 2 == 0 else 4700985), 5270201+j, 5270301+j
        for j, mode in enumerate(['single', 'single', 'dual', 'null']):
            seed = 5270401+j
            sign = 1 if j % 2 == 0 else -1
            yield [seed, -3, 75*sign, 20*sign, 1, 0, 450, 2550, mode, '10'], 1, seed, seed
    else:
        raise ValueError(group)


if __name__ == '__main__':
    if not (dest/'probe').exists():
        build()
    for args in trials(sys.argv[1]):
        check(*args)
