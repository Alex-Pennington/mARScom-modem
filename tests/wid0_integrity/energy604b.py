# SPDX-License-Identifier: GPL-3.0-or-later
"""Full paired test of the frozen energy rule. Run in private 603 scratch."""
from collections import Counter
from pathlib import Path
import json
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

from common604 import select
from draw603 import reduced
from flat_receipts import MANIFEST, image
from order523 import change, run
from pool_worker import score

DEST = Path('energy604b')
RULE = r'''
        if (!weak_block && ip->input_bits == 40 && !called604 && v != refined) {
            std::vector<int> other(nbits);
            for (int j=0;j<40;++j) {
                int state = 0;
                for (int k=1;k<=6;++k) state |= refined[(j+40-k)%40] << (k-1);
                int pair = code.out(state,refined[j]);
                other[(2*j*ip->increment)%nbits] = pair&1;
                other[((2*j+1)*ip->increment)%nbits] = (pair>>1)&1;
            }
            int disputes=0, wins=0;
            for(int j=0;j<40;++j){
                int a=2*interleaved[2*j]+interleaved[2*j+1];
                int b=2*other[2*j]+other[2*j+1];
                if(a==b) continue;
                ++disputes;
                double margin=0;
                for(int o=0;o<NF;++o) if(used[j][o])
                    margin += std::norm(corr[j][4*o+a])-std::norm(corr[j][4*o+b]);
                wins += margin>0;
            }
            if(disputes && disputes==wins) {
                refined=v;
                std::fprintf(stderr,"retain604 %d %d\n",r.blocks_decoded,wins);
            }
        }
'''


def build():
    shutil.copytree('order523', DEST, ignore=shutil.ignore_patterns('probe'))
    h = DEST/'m110d/appd_walsh.h'
    s = change(h.read_text(), '        // Deep fades can leave',
               '        bool called604=false;\n        // Deep fades can leave')
    s = change(s, 'if (recovery_delay)\n                refined = walsh_recover',
               'if (recovery_delay) called604=true;\n            if (called604)\n                refined = walsh_recover')
    key = '        if (weak_block && v != refined) break;'
    h.write_text(change(s,key,RULE+key))
    src = DEST/'bench.cpp'
    s = change(src.read_text(), '    std::vector<int> bits;',
               '    const size_t after_first = (chips.size()+40*kWalshLen)*sps;\n    std::vector<int> bits;')
    s = change(s, 'const double phase = 2.0 * M_PI * kCarrierHz * (i % kSampleRate) / kSampleRate;', r'''
        double phase = 2.0 * M_PI * kCarrierHz * (i % kSampleRate) / kSampleRate;
        if (excursion604 && i>lead+after_first)
            phase += 2*M_PI*10.0*std::min<size_t>(i-lead-after_first,40*kWalshLen*sps)/kSampleRate;''')
    s = change(s, '    appe::Stats stats;', '    excursion604=(mode=="shift");\n    appe::Stats stats;')
    src.write_text('inline bool excursion604;\n'+s)
    subprocess.run(['g++','-std=c++17','-O2','-pthread','-static','-s','-ffp-contract=off',
                    '-Wl,--build-id=none','-Ienergy604b',src,'-o',DEST/'probe'],check=True)


def test(root):
    files = image(root, MANIFEST)
    anchors = list(select(files))
    seeds = [(order,row[0]) for order,row in anchors if score(row)=='WWW']
    anchors.append((1,json.loads(files['39-arm64/results/batch-0431.json'])[2][6]))
    assert anchors[-1][1][0][0]==4806902
    cases = [('known',o,row[0],reduced(row)) for o,row in anchors]
    for seed,(order,t) in enumerate(seeds,29120301):
        for kind,snr,mode in [('strong',8,'dual'),('weak',-3,'dual'),
                              ('stress',8,'shift'),('noise',-3,'null')]:
            cases.append((kind,order,[seed,snr,*t[2:8],mode,t[9]],None))
    totals = Counter()
    for kind,order,t,original in cases:
        t = t[:-1]+['0']
        with TemporaryDirectory() as d:
            wave = Path(d)/'wave'
            sig,trial,log = run(t,order,wave,exe=DEST/'probe')
            digest,old,_ = run(t,order,wave,True)
            assert sig==digest and old[:2]==trial[:2]
        a,b = old[2][0],trial[2][0]
        if original:
            assert a==original[2][0] and old[1]==original[1]
        label = score([t,old[1],[a,b]])[:2]
        print(kind,t[0],label,'same',a==b,[s for s in log if s.startswith('retain604')],flush=True)
        totals[kind,label]+=1
        safe_prefix = False
        if label == 'MM' and a!=b and a[:-1]==b[:-1] and len(a[-1])==len(b[-1])<=len(old[1]):
            n = len(a[-1])
            err = [int(x[-1],16)^int(old[1][:n],16) for x in [a,b]]
            safe_prefix = not (err[1] & ~err[0])
            print('prefix errors',*[x.bit_count() for x in err],safe_prefix)
        if (a[:4]!=b[:4] or (a!=b and label!='WE' and not safe_prefix) or
                (kind=='noise' and label!='MM') or
                (t[0] in (4810483,4810561,4910396) and label!='WE')):
            print('STOP',kind,t[0])
            return
    print(totals, 'preliminary', bool(totals['weak','WE']+totals['strong','WE']))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    build()
    test(Path(sys.argv[1]))
