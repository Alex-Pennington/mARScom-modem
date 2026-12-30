# SPDX-License-Identifier: GPL-3.0-or-later
"""Bound final-word repairs versus exposure on the verified archive, no decoding."""
from collections import Counter
from paired603aq import image,MANIFEST,json,Path,sys,score
from payload_audit import fixture


def category(truth,a,label):
    assert len(truth)%10==2
    n = len(truth)
    data = a[-1]
    if label=='E':
        assert data==truth
        return 'exact'
    if label=='M':
        if len(data)<n+8:
            return 'short'
        if not a[1] or a[4]*10<n+8:
            return 'ineligible'
        assert data[n:n+8]!='4b65a5b2'
        return ('expose' if data[:n-2]!=truth[:-2] else 'possible')+(
            '_last_bad' if data[n-2:n]!=truth[-2:] else '_last_ok')
    assert label=='W'
    if not a[1] or a[3]!=4*n or len(data)!=n:
        return 'unaligned'
    early,last = data[:-2]!=truth[:-2],data[-2:]!=truth[-2:]
    assert early or last
    return 'both' if early and last else ('early' if early else 'last')


def cases(root):
    files = image(root,MANIFEST)
    for arch,start,n in [('arm64',4800000,10368),('x86_64',4900016,10352)]:
        seen = set()
        for i in range(648):
            for row in json.loads(files[f'39-{arch}/results/batch-{i:04d}.json'])[2]:
                t,truth,(a,p) = row
                if t[0]<start:
                    continue
                assert t[0] not in seen and t[8]=='dual'
                seen.add(t[0])
                if len(truth)%10!=2:
                    continue
                assert truth==fixture(t[0])
                locked = p if a[2:4]==p[2:4] else a
                s,_,l = score(row)
                yield arch,t,truth,(a,locked),(category(truth,a,s),category(truth,locked,l))
        assert seen==set(range(start,start+n))


def report(root):
    counts = Counter()
    for arch,t,_,_,labels in cases(root):
        counts[arch,t[4],labels]+=1
    for arch in ('arm64','x86_64'):
        for delay in (None,1):
            rows = Counter()
            for (a,d,pair),n in counts.items():
                if a==arch and (delay is None or delay==d):
                    rows[pair]+=n
            print(arch,delay,sum(rows.values()),dict(rows))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
