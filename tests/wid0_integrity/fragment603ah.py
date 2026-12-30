# SPDX-License-Identifier: GPL-3.0-or-later
"""Account for unequal undelivered fragments separately from EOM outcomes."""
from collections import Counter
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import sys
from fresh603ag import cases,fixture
from neighbor603n import image, MANIFEST, run, score


def compare(truth,x,y):
    ref,a,b = map(bytes.fromhex,(truth,x,y))
    n = min(len(ref),len(a),len(b))
    r,u,v = (int.from_bytes(t[:n],'big') for t in (ref,a,b))
    old,new = r^u,r^v
    fixed,added = (old&~new).bit_count(),(new&~old).bit_count()
    assert old.bit_count()-fixed+added==new.bit_count()
    return dict(common=n,old=old.bit_count(),new=new.bit_count(),fixed=fixed,added=added,
                extra_a=max(0,len(a)-len(ref)),extra_b=max(0,len(b)-len(ref)))


def archive(root):
    files = image(root,MANIFEST)
    for arch,low,count,missing in [('arm64',4800000,10368,4322),('x86_64',4900016,10352,4350)]:
        counts = Counter()
        seen = set()
        for i in range(648):
            for row in json.loads(files[f'39-{arch}/results/batch-{i:04d}.json'])[2]:
                t,truth,(a,p) = row
                if t[0]<low:
                    continue
                assert t[0] not in seen
                seen.add(t[0])
                if score(row)[::2]!='MM':
                    continue
                b = p if a[2:4]==p[2:4] else a
                assert not a[2] and not b[2]
                counts['both_missing']+=1
                counts['unlocked_eom']+=int(bool(p[2]))
                counts['nonempty_either']+=int(bool(a[-1] or b[-1]))
                if a[-1]==b[-1]:
                    continue
                assert truth==fixture(t[0])
                counts['changed']+=1
                counts['unequal_length']+=int(len(a[-1])!=len(b[-1]))
                delta = compare(truth,a[-1],b[-1])
                counts.update(delta)
                counts['new_bit_cases']+=int(delta['added']>0)
                counts['worse_cases']+=int(delta['old']<delta['new'])
                counts['exact_to_error']+=int(delta['old']==0 and delta['new']>0)
                counts['common_changed']+=int(delta['fixed']+delta['added']>0)
        assert seen==set(range(low,low+count)) and counts['both_missing']==missing
        print(arch,dict(counts),flush=True)


def fragment(exe):
    args = list(cases())[6]
    assert args[0]==29123007
    with TemporaryDirectory() as tmp:
        _,(_,truth,(a,p,c)),log = run([args[0],*args[2:10],'021'],args[-1],
                                      Path(tmp)/'wave',exe=exe)
    assert truth==fixture(args[0]) and all(x[2:4]==[0,-1] for x in (a,p,c))
    assert a[-1]!=c[-1] and c[5:8]==[1,1,1]
    print('fragment bytes',len(truth)//2,[len(x[-1])//2 for x in (a,p,c)],
          'same veto',p==c,compare(truth,a[-1],c[-1]))
    print([l for l in log if l.startswith(('Union603 ','Replace603 '))])


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    archive(Path(sys.argv[1]))
    fragment(Path(sys.argv[2]).resolve())
