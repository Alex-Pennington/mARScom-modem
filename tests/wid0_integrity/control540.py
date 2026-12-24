# SPDX-License-Identifier: GPL-3.0-or-later
"""Matched signal-present / signal-removed challenge at two retained locks.
Freeze 8 pairs. Reject 539 standalone on any wrong or noise acceptance.
Record the secondary veto requiring membership in both template families.
"""
from contextlib import ExitStack
import redraw540 as rd
from redraw540 import Path, np, S, patch, os, reference, audit
from time import process_time, monotonic
from resource import getrusage, RUSAGE_CHILDREN, RUSAGE_SELF

OUT = Path('control540')
CASES = [(S,3,5404001),(5370503,4,5405001)]


def overlay(src,old,new):
    if 'parts537[1]=to_baseband(fresh' in new:
        key = '    parts537[1]=to_baseband(fresh,kSampleRate,4);'
        new = rd_native(new,key,r'''
    // Match variance and filter. Check waveform identity before the switch.
    auto noise540=fresh;
    appe::Rng rng540(std::stoull(std::getenv("DRAW540")),1);
    for(auto& x:noise540)x=std::sqrt(stats.noise_var)*rng540.normal();
    appe::run_biquads(appe::audio_filter(cfg,kSampleRate),noise540);
    auto noisebb540=to_baseband(noise540,kSampleRate,4);
    auto mixed540=to_baseband(fresh,kSampleRate,4);
    for(size_t k=0;k<mixed540.size();++k)
        if(std::abs(mixed540[k]-noisebb540[k]-parts537[0][k])>1e-11)std::abort();
    const bool remove540=std::atoi(std::getenv("REMOVE540")) &&
        std::string(std::getenv("DRAW540"))!=std::getenv("ORIG540");
    parts537[1]=remove540?noisebb540:mixed540;''')
    return rd_native(src,old,new)


rd_native = rd.change


def build():
    with patch.object(rd,'OUT',OUT), patch.object(rd,'change',overlay):
        rd.build()


def run():
    build()
    for arm in (0,1):
        path = OUT/str(arm)
        path.mkdir(exist_ok=True)
        exe = path/'probe'
        if not exe.exists():
            exe.symlink_to((OUT/'probe').resolve())
        for s,i,first in CASES:
            seed = rd.json.loads((rd.root/str(s)/'receiver').read_text())[2]
            assert seed not in range(first,first+4)
            with patch.object(rd,'OUT',path),patch.dict(os.environ,REMOVE540=str(arm),ORIG540=str(seed)):
                rd.generate(s,i,first)


def examine(row,truth):
    assert 'loss' in row
    words = row['words']
    loss = row['loss']
    k = loss.sum(2).argmin(1)
    if len(set(k))>1:
        assert str(row['why'])=='disagreement'
        return 'disagreement',None,None,None
    j = k[0]
    pick = words[j]
    support = [int(pick in pool) for pool in row['pools']]
    both = any(support[:3]) and any(support[3:])
    delta = np.delete(loss-loss[:,j:j+1],j,axis=1)
    robust = delta.sum(2)-np.maximum(0,delta.max(2))
    assert (robust.min()>1e-7)==(row['pick']==pick)
    return str(row['why']),None if truth is None else int(pick^truth).bit_count(),both,robust.min()


def summarize():
    for arm in (0,1):
        for s,i,first in CASES:
            for seed in range(first,first+4):
                with np.load(OUT/str(arm)/f'{s}_{i}_{seed}.npz') as row:
                    truth = None if arm else reference(s,i)
                    print(arm,s,i,seed,round(float(row['quality']),4),int(row['alt']),
                          'present',truth in row['words'] if not arm else None,
                          *examine(row,truth),flush=True)


if __name__=='__main__':
    start = monotonic(),process_time()
    run()
    summarize()
    child = getrusage(RUSAGE_CHILDREN)
    print('wall,parent CPU,child CPU,peak KiB parent and child',
          monotonic()-start[0],process_time()-start[1],child.ru_utime+child.ru_stime,
          getrusage(RUSAGE_SELF).ru_maxrss,child.ru_maxrss)
