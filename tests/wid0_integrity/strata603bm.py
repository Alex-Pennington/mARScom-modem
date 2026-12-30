# SPDX-License-Identifier: GPL-3.0-or-later
"""Count disjoint archive exposure opportunities without rerunning the receiver."""
from marker603bi import Path,sys,image,MANIFEST,json,score,residual,EXCLUDE
from pool_worker import design


def report(root):
    files = image(root,MANIFEST)
    unique = {}
    for arch,name in [('arm64','aarch64'),('x86_64','x86_64')]:
        roster = design(name)
        for kind,start,end in [('single',675,693),('bridge',699,708)]:
            rows = [r for i in range(start,end)
                    for r in json.loads(files[f'39-{arch}/results/batch-{i:04d}.json'])[2]]
            assert [r[0] for r in rows]==roster[start*16:end*16]
            for t,truth,_ in rows:
                assert unique.setdefault(t[0],(t,truth))==(t,truth)
            exact = [r for r in rows if score(r)=='EEE']
            partial = [r for r in exact if r[0][0] not in EXCLUDE and
                       residual(r) and residual(r)[0] in (3,4)]
            calls = [r for r in partial if r[2][0][5]]
            changes = [r for r in calls if r[2][0][6]]
            print(arch,kind,len(rows),len(exact),len(partial),len(calls),
                  [(r[0][0],residual(r)[0]) for r in changes])
    assert len(unique)==720


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
