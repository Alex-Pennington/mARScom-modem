# SPDX-License-Identifier: GPL-3.0-or-later
"""Check symmetric intersection on saved off-grid traces, then erase coded evidence."""
from symmetric1068 import (Path,sys,Random,columns,symmetric,packed,rolling)


def errors(truth,w):
    return sum((a^b).bit_count() for a,b in zip(truth,w,strict=True))


def pinned(folder,key):
    data = columns(folder,folder,key,'.cache')
    pin = (folder/(key+'.pin')).read_bytes()
    assert len(pin)==272 and packed(rolling(data[0]))==pin[32:]
    return data


def compare(data,truth):
    old,new,_ = symmetric(*data)
    def score(group):
        return sorted(errors(truth,w) for w in group)
    return [errors(truth,packed(rolling(x))) for x in data[:2]],score(old),score(new)


def timing(folder):
    for seed in (10500101,10500102):
        truth = Random(seed).randbytes(240)
        for i in (1,2):
            key = f'{seed}-{i}'
            data = pinned(folder,key)
            print(key,*compare(data,truth),flush=True)


def erase(data,start,n):
    out = [x.copy() for x in data]
    for x in out:
        assert 0<=start<start+n<=1920
        x[2*start:2*(start+n),:] = 0
    return out


def challenge(folder):
    for seed in (10500101,10500102):
        truth = Random(seed).randbytes(240)
        data = pinned(folder,f'{seed}-0')
        for n in (3,6,7,8):
            print(seed,'erase',n,*compare(erase(data,657,n),truth),flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    timing(Path(sys.argv[1]))
    challenge(Path(sys.argv[1]))
