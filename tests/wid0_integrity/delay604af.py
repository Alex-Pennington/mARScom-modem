# SPDX-License-Identifier: GPL-3.0-or-later
"""Observe the native lag gate separately from eligibility and search."""
from fragment604ac import Path,sys,cases,kit,build,replay


def observe(f):
    rx = f.with_name('appd_rx.h')
    k = '            decode_walsh({'
    kit.replace(rx,k,r'''
            std::fprintf(stderr,"Frames %d %zu %d\n",int(flat604),recovery_frames_.size(),nfixed_);
            (void)recovery_path_delay();
'''+k)
    k = '        return path_delay;'
    kit.replace(rx,k,r'''
        std::fprintf(stderr,"Profile %d %d %d",int(flat604),path_delay,sps_);
        for(double x:profile)std::fprintf(stderr," %a",x);
        std::fputc('\n',stderr);
'''+k)
    k = '                recovery_delay = in.path_delay();'
    kit.replace(f,k,k+r'''
                std::fprintf(stderr,"Called %d %d\n",int(flat604),recovery_delay);
''')
    k = '    constexpr int channels = 40;'
    kit.replace(f,k,r'''
    std::fprintf(stderr,"Entry %d %ld\n",int(flat604),block);
'''+k)


def peaks(v,sps):
    radius = 8*sps
    assert len(v)==2*radius+1 and v[radius]>0
    inner,outer = [],[]
    for j in range(1,len(v)-1):
        d = j-radius
        if d and v[j]>max(v[j-1],v[j+1]):
            group = inner if abs(d)<2*sps else outer
            group.append((v[j]/v[radius],d))
    return [max(g,key=lambda x:x[0],default=(0,0)) for g in (inner,outer)]


def detail(log,k):
    def rows(name):
        return [x.split()[2:] for x in log if x.startswith(f'{name} {k} ')]
    frames, = rows('Frames')
    calls = rows('Called')
    profiles = rows('Profile')
    assert len(profiles)==1+len(calls) and len(calls)<=1
    assert all(x==profiles[0] for x in profiles)
    delay,sps,*values = profiles[0]
    points = peaks(list(map(float.fromhex,values)),int(sps))
    height,d = points[1]
    assert int(delay)==(d if height>0.45 else 0)
    assert not calls or calls==[[delay]]
    entries = rows('Entry')
    assert bool(entries)==bool(calls and int(delay))
    return frames,[(d,round(h,6)) for h,d in points],delay,len(calls),len(entries)


def report(d):
    if not (d/'baseline').exists():
        kit.build(d/'baseline')
    build(d/'lag',observe)
    for lag in (.5,1):
        for snr in (-3,8):
            row = list(dict(cases())['control2'])
            row[1],row[4] = snr,lag
            base,_ = replay(d,d/'baseline',row)
            actual,log = replay(d,d/'lag',row)
            assert base==actual
            _,truth,pair = actual
            for k,arm in enumerate(pair):
                n = ((int(truth,16)^int(arm[-1],16)).bit_count()
                     if arm[:4]==(1,1,1,len(truth)*4) else None)
                print(lag,snr,k,detail(log,k),arm[:5],n,flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]).resolve())
