# SPDX-License-Identifier: GPL-3.0-or-later
"""Enumerate small unions of time-indexed K=7 paths, score without labels."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from dispute1055 import capture,sha256,packed,observe,three,render,full,contrast
from repeat1059 import unpacked
from join1058 import bound


def paths(words,cap=256):
    # A partial path can always follow its last donor to the end.
    # Count first so that large unions need no materialized bit strings.
    n = len(words[0])
    assert all(len(w)==n for w in words)
    count = bound([0]*n,words)[1]
    if count>cap:
        return count,None
    values = [0]
    for j in range(n):
        # Bit j is the new bit, bits j-6..j-1 are the prior state.
        shift = max(j-6,0)
        mask = (1<<(j-shift))-1
        edges = {sum(w[k]<<(k-shift) for k in range(shift,j+1)) for w in words}
        values = [x|(b<<j) for x in values for b in (0,1)
                  if (((x>>shift)&mask)|(b<<(j-shift))) in edges]
        assert 0<len(values)<=count
    assert len(values)==len(set(values))==count
    return count,values


def winner(n,beats):
    if n<2:
        return None
    # Losing or tying any contest eliminates a strict winner.
    k = 0
    for j in range(1,n):
        if not beats(k,j):
            k = j
    return k if all(k==j or beats(k,j) for j in range(n)) else None


def choose(y,waves):
    def beats(i,j):
        gap = contrast(y,full(waves[i]),full(waves[j]))
        return gap is not None and min(gap)>0
    return winner(len(waves),beats)


def run(root,d,old,more,fresh):
    assert sha256((root/'core.py').read_bytes()).hexdigest()==(
        '2354324ab8ecaeb9c663031332b39dc9a46ced3e185b98884c632ff48e6e4871')
    sys.path[:0] = [str(root),str(root/'third_party/m110-modem/test/harris')]
    import core
    for seed in (10500102,10500101,10030102):
        traces,pcm,truth = capture(root,d,old,more,fresh,seed)
        groups = [three(t[:3840]) for t in traces]
        assert not any(t for _,t in groups)
        rolling = [packed(observe(t,1920)[0]) for t in traces]
        words = list(dict.fromkeys(rolling+[w for group,_ in groups for w in group]))
        count,values = paths([unpacked(w) for w in words])
        print(seed,len(words),'paths',count,flush=True)
        if values is None:
            print('over budget')
            continue
        donors = [x.to_bytes(240,'little') for x in values]
        assert set(words)<=set(donors)
        waves = [render(root,d,w,()) for w in donors]
        indices = [choose(y,waves) for y in pcm]
        print('truth index',donors.index(truth),'winners',indices,
              'errors',[None if i is None else
                        (values[i]^int.from_bytes(truth,'little')).bit_count() for i in indices],
              flush=True)
        del waves


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(Path(sys.argv[1]).resolve(),Path(tmp),*map(Path,sys.argv[2:]))
