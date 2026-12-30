# SPDX-License-Identifier: GPL-3.0-or-later
"""Stock-only word gate attribution for the two 604hr damaged inputs."""
from pathlib import Path
from unittest.mock import patch
from tempfile import TemporaryDirectory
import subprocess
import kit604ab as kit
from joint604hr import PANEL

LOG=r"""
        std::fprintf(stderr,"Gate %ld %.12g %d %d %d %d %d %d %d\n",
           (pos-in.start_sym)/(nsym*kWalshLen)-1,bq,int(alt_wins),
           int(weak_block),int(!pending.empty()),int(v!=refined),
           int(regular604!=refined),int(recovery_delay_measured),recovery_delay);
"""


def build(dest):
    replace=kit.replace
    def edit(file,key,value):
        if file.name=='appd_walsh.h':
            mark='        // Deep fades can leave'
            replace(file,mark,'        const auto regular604=refined;\n'+mark)
            mark='        if (weak_block && v != refined) break;'
            replace(file,mark,LOG+mark)
        elif 'redraw(c.seed, 60410)' not in value:
            replace(file,key,value)
    copy=kit.shutil.copyfile
    def fixture(src,dst,*args,**kw):
        out=copy(src,dst,*args,**kw)
        if Path(src).name=='paired604ab.cpp':
            replace(dst,'arm<2','arm<1')
        return out
    with patch.object(kit,'replace',edit),patch.object(kit.shutil,'copyfile',fixture):
        kit.build(dest)


def run(exe,d):
    for order,args in PANEL[::3]:
        p=subprocess.run(list(map(str,[exe,args[0],'short',*args[1:],'both',order,d/'wave'])),
                         check=True,capture_output=True,text=True,timeout=90)
        ref,arm=p.stdout.splitlines()
        row=arm.split()
        assert row[1:5]==['1','1','1',str(len(ref)*4)]
        print(args[0],(int(ref,16)^int(row[-1],16)).bit_count(),flush=True)
        print(p.stderr,flush=True)


if __name__=='__main__':
    with TemporaryDirectory() as tmp:
        d=Path(tmp)
        build(d/'gates')
        run(d/'gates',d)
