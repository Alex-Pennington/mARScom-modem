"""Check the 778 exposure on a continuous envelope before adding independent noise."""
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest.mock import patch

from fade778 import driver as base_driver
from state776 import once
import trio775


def driver():
    s = once(base_driver(), '#include <cstdlib>', '#include <cstdlib>\n#include <cmath>')
    s=once(s,'        if(i==1 && mute)std::fill(x.begin(),x.end(),0);',
           '        if(i==1 && mute)x.assign(1161,0.f);')
    s=once(s,'gap>30000','gap>31200')
    s=once(s,'|| !b.clean || !b.eom_seen','|| !b.eom_seen')
    s=once(s,'if(block.erased || !(block.snr_db>=c.clean_min_snr_db_uncoded))',
           'if(block.erased)')
    s=once(s,'        int errors=0;', """        if(b.clean!=(floor>=c.clean_min_snr_db_uncoded)) return 9;
        int errors=0;""")
    s=once(s,'"-1 0 0 -"','"-1 0 0 0 -"')
    s=once(s,'%.6f ",errors,b.detect_metric,floor','%.6f %d ",errors,b.detect_metric,floor,int(b.clean)')
    start=s.index('        if(i==2 && std::atoi(argv[6]))')
    end=s.index('        pcm.insert',start)
    return s[:start]+r'''        if(i==2) {
            int condition=std::atoi(argv[6]);
            if(size!=480 || condition<0 || condition>2) return 7;
            std::mt19937 noise(seed+100000);
            double sum=0;
            for(float v:x) sum+=double(v)*v;
            double sigma=std::sqrt(sum/x.size()*1e-5);
            for(int j=0;j<int(x.size());++j) {
                int t=j-4*(kSyncLen+kModeBlockLen+184);
                double gain=condition==1 ? 0.25 : 1.0;
                if(condition==2 && t>=0 && t<256)
                    gain=0.625+0.375*std::cos(2*kPi*t/256);
                double z=0;
                for(int n=0;n<12;n++) z+=std::ldexp(double(noise()),-32)-0.5;
                x[j]=float(gain*x[j]+sigma*z);
            }
        }
'''+s[end:]


def run(root,seed,blank,condition):
    for gap in (31200,2400,0) if condition==1 else (31200,0):
        args = [seed,480,blank,gap,1,condition]
        lines = subprocess.check_output([root/'trio',*map(str,args)],text=True,timeout=120).splitlines()
        assert len(lines)==3
        for arm,line in enumerate(lines):
            i,join,end,errors,metric,floor,clean,payload=line.split()
            inside = int(join)<float(end)
            assert int(i)==arm and (gap==2400 or inside==(gap==0)),(args,line[:48])
            if gap==31200 and arm==0:
                reference=(payload,clean)
            if not inside or (arm and not blank) or (arm==2 and reference[1]=="1"):
                assert len(payload)==960 and (payload,clean)==reference
                assert (0.45<=float(metric)<0.82) if blank else float(metric)>=0.82
            else:
                assert int(errors)==-1 and payload=='-'
            print(seed,blank,condition,join,end,i,errors,metric,floor,clean,flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        with patch.object(trio775,'SOURCE',driver()):
            trio775.build(Path(sys.argv[1]).resolve(),root)
        for seed in (7790201,7790202):
            for blank in (0,64):
                for condition in (0,1,2):
                    run(root,seed,blank,condition)
