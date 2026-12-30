# SPDX-License-Identifier: GPL-3.0-or-later
"""Exposure to selection changes on four separate payloads chosen before replay."""
from silent604dy import image, MANIFEST, json, score, sha256, Path, sys
from masks604fe import e, sets, patch


def select(root, seen):
    files = image(root, MANIFEST)
    for order, arch in enumerate(('arm64', 'x86_64'), 1):
        rows = [r for i in range(648)
                for r in json.loads(files[f'39-{arch}/results/batch-{i:04d}.json'])[2]
                if (order == 1 or r[0][0] >= 4900016) and r[0][0] not in seen
                and r[0][1] == -5 and r[0][4] == .5 and len(r[1]) >= 40
                and r[2][0][:4] == [1, 1, 1, 4*len(r[1])] and r[2][0][5] == 0]
        for label in ('WWW', 'EEE'):
            choices = [r for r in rows if score(r) == label and
                       (label == 'EEE' or r[1][20:30] != r[2][0][-1][20:30])]
            def key(r):
                t = r[0]
                return (t[5] != 6, t[2:4] != [75,20], sha256(f'604fe-{t[0]}'.encode()).digest())
            yield order, label, min(choices, key=key)


CASES = [(1,'WWW',4805682,1), (1,'EEE',4805360,1),
         (2,'WWW',4905845,-1), (2,'EEE',4902120,1)]


def check(d, order, label, seed, sign, archived=None):
    lo, hi = (300,2700) if label=='WWW' else (450,2550)
    t = [seed,-5,75*sign,20*sign,.5,6,lo,hi,'dual']
    traces = {}
    for m in (1,3):
        (ref,arms,wave), raw = e.run(d,d/'probe',t,10*m+order)
        low = raw[:len(wave)]
        q,b = e.parse(raw[len(wave):])[0]
        assert wave[18944*8:] == low[18944*8:] and wave != low
        if m==1:
            common = ref,low,wave[:8832*8],q
            first = wave
            if archived:
                assert t==archived[0][:9] and ref==archived[1]
        else:
            assert common==(ref,low,wave[:8832*8],q) and first!=wave
        assert len(b)>=4 and b[2][4] is not None
        err = e.tr.errors(ref,arms[0])
        if err is not None:
            assert b[2][4][-1]==arms[0][-1][20:30]
        traces[m] = b
        print(seed,m,arms[0][:5], 'stock errors',err,
              'flat errors',e.tr.errors(ref,arms[1]),flush=True)
    a,b = traces.values()
    print(seed,'changes pre/post',changes(sets(a),sets(b)),
          'word delta',e.distance(a[2][4],b[2][4]),flush=True)


def changes(left,right):
    assert len(left)==len(right)==40
    return [[j for j in range(40) if left[j][k]!=right[j][k]] for k in range(2)]


def report():
    records = [None]*4
    if len(sys.argv)>1:
        root, seen = map(Path,sys.argv[1:])
        chosen = list(select(root,set(map(int,seen.read_text().split()))))
        assert [(o,l,r[0][0]) for o,l,r in chosen]==[x[:3] for x in CASES]
        records = [r for o,l,r in chosen]
    edit=e.tr.EDIT.replace('start(2),low.end(),y.begin()+start(2)',
                           'start(2)-128,low.end(),y.begin()+start(2)-128')
    with e.TemporaryDirectory() as tmp:
        d=Path(tmp)
        with patch.object(e.tr,'EDIT',edit):
            e.tr.build(d/'probe')
        for case,r in zip(CASES,records):
            check(d,*case,r)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report()
