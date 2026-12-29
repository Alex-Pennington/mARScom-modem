# SPDX-License-Identifier: GPL-3.0-or-later
"""Causal block ablation on the one 604b stop. Run after 604b."""
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory

from energy604b import DEST, change, run, score
from strong603 import bits


def build(out):
    shutil.copytree(DEST, out, ignore=shutil.ignore_patterns('probe'))
    src = out/'bench.cpp'
    src.write_text('inline int mask604;\n'+change(src.read_text(),
                   'draw_order=std::stoi(argv[12]);','draw_order=1; mask604=std::stoi(argv[12]);'))
    h = out/'m110d/appd_walsh.h'
    s = change(h.read_text(), 'if(disputes && disputes==wins)',
               'if(disputes && disputes==wins && r.blocks_decoded<30 && (mask604 & (1<<r.blocks_decoded)))')
    marker = '        if (walsh_find_eom(outbits, r)) break;'
    h.write_text(change(s,marker,r'''
        std::fprintf(stderr,"stream604 %08x ",unsigned(kEOM));
        for (int bit:outbits) std::fputc('0'+bit,stderr);
        std::fputc('\n',stderr);
''' + marker))
    subprocess.run(['g++','-std=c++17','-O2','-pthread','-static','-s','-ffp-contract=off',
                    '-Wl,--build-id=none','-I'+str(out),src,'-o',out/'probe'],check=True)


def diagnose(tmp):
    t = [29120302,8,-75,-20,0.5,0,300,2700,'shift','0']
    wave = tmp/'wave'
    sig,trial,_ = run(t,1,wave,exe=DEST/'probe')
    digest,stock,_ = run(t,1,wave,True)
    assert sig==digest and stock[:2]==trial[:2]
    out = tmp/'trace'
    build(out)
    words = {}
    for mask in [0,28,32,60]:
        digest,row,log = run(t,mask,wave,True,exe=out/'probe')
        assert digest==sig and row[:2]==trial[:2]
        if mask in (0,60):
            assert row==(stock if mask==0 else trial)
        _,marker,stream = [s.split() for s in log if s.startswith('stream604 ')][-1]
        expected = bits(row[1]) + format(int(marker,16),'032b')
        assert len(expected)==240 and len(stream)>=240
        errors = [int(a!=b) for a,b in zip(stream,expected)]
        words[mask] = stream[:240]
        outcome = score([t,row[1],row[2]*2])[0]
        assert outcome == {0:'M',28:'M',32:'W',60:'E'}[mask]
        assert len(stream)==240 and sum(errors[:200])==(0 if mask & 28 else 55)
        assert sum(errors[200:208])==(0 if mask & 32 else 3)
        assert sum(errors[208:])==(0 if mask & 32 else 15)
        print(mask,outcome,len(stream),[sum(errors[i:i+40]) for i in range(0,200,40)],
              'last byte',sum(errors[200:208]),'EOM',sum(errors[208:]))
    assert words[0][:200]==words[32][:200] and words[28][:200]==words[60][:200]
    assert words[0][200:]==words[28][200:] and words[32][200:]==words[60][200:]


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as folder:
        diagnose(Path(folder))
