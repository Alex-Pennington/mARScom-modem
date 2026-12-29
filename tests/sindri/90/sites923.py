"""Identify the closest rival at each of the six positive 915 ties."""
from pathlib import Path
from random import Random
import sys
from tempfile import TemporaryDirectory

from cross885 import aligned
from observed921 import ANCHOR, build, local, nearest, points


def instrument(code):
    assert code.count(ANCHOR) == 1
    return code.replace(ANCHOR,ANCHOR+r"""
      if (m.rate == Rate::R12800 && f0 == 0 && f == 0 && variant == 0 &&
          o[0] > 0 && o[0] < 50 && o[0] == o[1])
        std::fprintf(stderr,"Y923 %d %.17g %.17g %d %.17g\n",int(s),fr.y[s].real(),
                     fr.y[s].imag(),int(scr[s]),fr.s2.empty()?fr.sigma2:double(fr.s2[size_t(s)]));
""")


def run(bundle,exe,z):
    with local(bundle) as (a,ns):
        original = ns['run']
        traces = []

        def record(tool,*args,**kw):
            stock = original(tool,*args,**kw)
            if tool != 'observer':
                return stock
            out = original(exe,*args,**kw)
            lines = out.stderr.splitlines()
            assert out.stdout == stock.stdout
            assert [l for l in lines if not l.startswith((b'Y923 ',b'T889 '))] == stock.stderr.splitlines()
            traces.append([l.split()[1:] for l in lines if l.startswith(b'Y923 ')])
            return out

        ns['run'] = record
        for a.seed,sites in ((9150101,[102,186,552]),(9150102,[150,474,1284])):
            a.truth = Random(a.seed).randbytes(240)
            pcm = aligned(ns,ns['render'](a.truth),a.seed,855)
            traces.clear()
            raw,soft,clean,variant = ns['observe'](pcm,1920)
            assert raw == a.truth and clean and variant == 0 and len(traces)==2 and traces[0]==traces[1]
            for j,(s,re,im,scr,s2) in zip(sites,traces[0],strict=True):
                assert 6*int(s)==j
                y = complex(float(re),float(im))
                i = int(scr)^sum(((raw[k//8]>>(k%8))&1)<<(j+5-k) for k in range(j,j+6))
                d = [(y.real-p.real)**2+(y.imag-p.imag)**2 for p in z]
                assert i == d.index(min(d))
                u,v,left,right,other = nearest(z,i,y)
                for k,cost in enumerate((u,v)):
                    assert abs((cost-d[i])/max(float(s2),1e-4)-soft[j+k]) < 0.00001
                print(a.seed,j,i,sorted(left),sorted(right),sorted(other),
                      sorted(i^t for t in left & right))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        d = Path(tmp)
        run(Path(sys.argv[1]).resolve(),build(d,Path(sys.argv[2]).resolve(),instrument),points(d))
