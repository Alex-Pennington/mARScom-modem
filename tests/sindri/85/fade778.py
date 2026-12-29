"""Paired #85 recovery on a data-only notch, compared by full output identity."""
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest.mock import patch

import short777
import trio775
from state776 import once


def driver():
    s = once(short777.SOURCE,'if (argc!=6)', 'if (argc!=7)')
    s = once(s,'        pcm.insert', '''        if(i==2 && std::atoi(argv[6])) {
            if(size!=480) return 7;
            std::fill_n(x.begin()+4*(kSyncLen+kModeBlockLen+208),64,0.f);
        }
        pcm.insert''')
    s = once(s, '#include <cstdio>', '#include <cstdio>\n#include <cstdlib>')
    prefix,sep,_=s.partition('        for(auto& b:events)')
    assert sep
    return prefix+r'''        if(events.size()>2) return 5;
        std::printf("%d %ld %.0f ",arm,join,events.front().end_s*kTxRate);
        if(events.size()==1) {
            std::puts("-1 0 0 -");
            continue;
        }
        auto& b=events.back();
        if(b.start_sample!=join || !b.clean || !b.eom_seen || b.end_reason!="eom" ||
           b.bits.size()!=3840 || b.bytes.size()!=480 || b.blocks.size()!=3) return 6;
        double floor=b.blocks.front().snr_db;
        for(auto& block:b.blocks) {
            if(block.erased || !(block.snr_db>=c.clean_min_snr_db_uncoded)) return 8;
            floor=std::min(floor,block.snr_db);
        }
        int errors=0;
        for(size_t j=0;j<third.size();j++) errors+=__builtin_popcount(b.bytes[j]^third[j]);
        std::printf("%d %.6f %.6f ",errors,b.detect_metric,floor);
        for(auto v:b.bytes) std::printf("%02x",int(v));
        std::puts("");
    }
}
'''


def test(root,seed,blank,damage):
    for gap in (30000,1200):
        args = [seed,480,blank,gap,1,damage]
        lines = subprocess.check_output([root/'trio',*map(str,args)],text=True,timeout=120).splitlines()
        assert len(lines)==3
        for arm,line in enumerate(lines):
            i,join,end,errors,metric,floor,payload=line.split()
            inside = gap==1200
            assert int(i)==arm and (int(join)<float(end))==inside
            if not inside and arm==0:
                reference=payload
            expected = not inside or arm==2 or (arm==1 and not blank)
            if expected:
                assert len(payload)==960 and payload==reference
                assert int(errors)>=0 and (int(errors)>0)==bool(damage)
                assert (0.45<=float(metric)<0.82) if blank else float(metric)>=0.82
            else:
                assert int(errors)==-1 and payload=='-'
            print(seed,blank,damage,gap,i,errors,metric,floor,flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        with patch.object(trio775,'SOURCE',driver()):
            trio775.build(Path(sys.argv[1]).resolve(),root)
        for seed in (7780201,7780202):
            for blank in (0,64):
                for damage in (0,1):
                    test(root,seed,blank,damage)
        print('48 observations verified')
