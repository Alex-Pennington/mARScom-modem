"""Identify the actual nearest competing labels at the selected symbol."""
from pathlib import Path
from tempfile import TemporaryDirectory
import sys

from map919 import nearest, points
from noise774 import local
from paths886 import scale_channel
from symbol889 import build

ANCHOR = '      symbol_llrs(m.rate, fr.y[s], scr[s], fr.s2.empty() ? fr.sigma2 : double(fr.s2[size_t(s)]), o);'


def instrument(code):
    assert code.count(ANCHOR) == 1
    return code.replace(ANCHOR,ANCHOR+r"""
      if (m.rate == Rate::R12800 && f0 == 0 && f == 0 && variant == 0 && s == 155)
        std::fprintf(stderr,"Y921 %.17g %.17g %d %.17g\n",fr.y[s].real(),fr.y[s].imag(),
                     int(scr[s]),fr.s2.empty()?fr.sigma2:double(fr.s2[size_t(s)]));
""")


def run(bundle,exe,z):
    from random import Random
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
            assert [l for l in lines if not l.startswith((b'Y921 ',b'T889 '))] == stock.stderr.splitlines()
            r, = [l.split()[1:] for l in lines if l.startswith(b'Y921 ')]
            traces.append(r)
            return out

        ns['run'] = record
        for payload,a.seed in ((9060101,9010104),(9070101,9070101)):
            a.truth = Random(payload).randbytes(240)
            x = ns['render'](a.truth)
            for arm in ns['arms']:
                traces.clear()
                raw,soft,clean,variant = ns['observe'](scale_channel(ns,855)(x,arm),1920)
                assert clean and variant == 0 and len(traces)==2 and traces[0]==traces[1]
                re,im,scr,s2 = traces[0]
                y = complex(float(re),float(im))
                def label(data):
                    return int(scr)^sum(((data[j//8]>>(j%8))&1)<<(935-j) for j in range(930,936))
                i = label(raw)
                d = [(y.real-p.real)**2+(y.imag-p.imag)**2 for p in z]
                assert i == d.index(min(d))
                u,v,left,right,other = nearest(z,i,y)
                for j,cost in enumerate((u,v)):
                    llr = min(50.,(cost-d[i])/max(float(s2),1e-4))
                    assert abs(llr-abs(soft[930+j])) < 0.00001
                print(payload,arm,label(a.truth),i,sorted(left),sorted(right),
                      sorted(other),soft[930:932])


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        d = Path(tmp)
        run(Path(sys.argv[1]).resolve(),build(d,Path(sys.argv[2]).resolve(),instrument),points(d))
