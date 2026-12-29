# SPDX-License-Identifier: GPL-3.0-or-later
"""Test uncompensated correlations on complete recordings, stock arm only."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from disjoint604e import MANIFEST, cases, image, reduced, run, score
from word604q import build, change, target


def flat(src):
    f = src/'m110d/appd_walsh.h'
    key = 'const cplx compensate = std::polar(1.0, -carrier_phase);'
    f.write_text(change(f.read_text(),key,'''const cplx compensate = (!use_predict && nsym==40)
                ? cplx(1.0,0.0) : std::polar(1.0,-carrier_phase);'''))


def compare(exe,order,t,wave,replay,ref):
    digest,base,_ = run(t,order,wave,replay)
    if ref is not None:
        assert base==ref
    checksum,trial,_ = run(t,order,wave,True,exe=exe)
    assert digest==checksum and base[:2]==trial[:2] and base[2][1]==trial[2][1]
    a,b = base[2][0],trial[2][0]
    def errors(x):
        if x[2] and x[3]==len(base[1])*4 and len(x[-1])==len(base[1]):
            return (int(x[-1],16)^int(base[1],16)).bit_count()
        return None
    before,after = score(base)[0],score(trial)[0]
    changed = before==after=='W' and a[-1]!=b[-1]
    print(t[0],wave.name,before,after,errors(a),errors(b),'markers',a[3],b[3],
          'changed wrong',changed,'calls',a[5],b[5],flush=True)
    return before+after,not changed and a[2:4]==b[2:4]


def check(root,base,patch=flat):
    order,t,want = target(root)
    roster = list(cases(image(root,MANIFEST),6,1,1))
    assert len({row[0][0] for _,row in roster}|{t[0]})==5
    with TemporaryDirectory() as tmp:
        d = Path(tmp)
        # Replay overwrites generated audio. Keep the original generator
        # so short controls need not contain a complete word 9.
        noise = '        Rng rng(c.seed, 1);\n        for (auto& s : y) s += sd * rng.normal();'
        build(d/'src',noise=noise,instrument=patch)
        exe = d/'src/probe'
        selected = [compare(exe,order,t,base/f'wave{m}',True,None) for m in (6,7)]
        control = [compare(exe,o,row[0],d/str(row[0][0]),False,reduced(row)) for o,row in roster]
        assert [s[0] for s,_ in selected+control]==list('EWEWEW')
        ok = all(flag and s[1]=='E' for s,flag in selected)
        ok &= all(flag and s in ('EE','WE','WW') for s,flag in control)
        ok &= any(s=='WE' for s,_ in control)
        print('advance to further validation' if ok else 'reject')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    check(*map(Path,sys.argv[1:]))
