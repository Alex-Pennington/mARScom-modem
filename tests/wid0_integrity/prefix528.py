# SPDX-License-Identifier: GPL-3.0-or-later
"""Is the undecorated, incomplete stock prefix a useful check on restored EOM?
Use only the common bytes through the proposed EOM. No acceptance policy."""
from edges528 import powers, rescue528 as r
from capture525 import setup
from tempfile import TemporaryDirectory


def compare(t,order,seed,noise):
    r.os.environ.update(PAYLOAD524=str(seed),NOISE526=str(noise),SHIFT524='0')
    with TemporaryDirectory() as tmp:
        path = r.Path(tmp)/'audio'
        t = [*t[:-1],'0']
        sha, (_, ref, [stock]), _ = r.run(t,order,path,exe=r.dest/'probe')
        assert stock[1] and not stock[2]
        x = r.np.fromfile(path,dtype=r.np.float64)
        r.weight(x,next(powers(x))).tofile(path)
        _, (_, _, [restored]), _ = r.run(t,order,path,True,r.dest/'probe')
        assert all(restored[:3]) and restored[3] == len(restored[-1])*4
        a,b = map(r.unpack,(stock[-1],restored[-1]))
        n = min(len(a),len(b))
        assert n>0
        def blocks(v):
            return [int(v[i:i+40].sum()) for i in range(0,len(v),40)]
        print(seed,sha[:16],'stock bits',len(a),'compared',n,'total',len(b),
              'disagreement',blocks(a[:n]^b[:n]))
        truth = r.unpack(ref)
        assert len(truth)==len(b)
        print('prefix errors',blocks(a[:n]^truth[:n]),'proposed errors',blocks(b^truth),flush=True)


if __name__=='__main__':
    compare(*next(r.cases('check')))
    compare(*setup(4710427),4710427,4710427)
    compare(*setup(4700096),4700096,4700096)
    compare(*setup(4700096),5282803,5282903)
