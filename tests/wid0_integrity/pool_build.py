# SPDX-License-Identifier: GPL-3.0-or-later
"""Native Linux build. Run in an empty directory with source repo argument."""
from pathlib import Path
import sys, subprocess, zipfile, hashlib, platform, shutil
import generate,predictive_panel
src=Path(sys.argv[1]).resolve()
scripts=Path(__file__).resolve().parent
generate.build(src)
predictive_panel.build()
subprocess.run(['g++','-std=c++17','-O2','-pthread','-static','-s','-ffp-contract=off','-Wl,--build-id=none','-Ipredictive','-DM110D_WALSH_FING_THR=2.0','predictive/bench.cpp','-o','receiver'],check=True)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
print('receiver',sha('receiver'),platform.machine(),flush=True)
for f in ('pool_worker.py','pool_verify.py'):
    shutil.copyfile(scripts/f,f)
Path('smoke').mkdir()
for f,args in [('pool_worker.py',[]),('pool_verify.py',['0'])]:
    subprocess.run([sys.executable,'-I',f,'smoke','4540999',platform.machine(),str(Path('smoke').resolve()),*args],check=True)
with zipfile.ZipFile('endpoint.zip','w') as z:
    for f in ['receiver','pool_worker.py','pool_verify.py']:
        info=zipfile.ZipInfo(f)
        info.external_attr=(0o100755 if f=='receiver' else 0o100644)<<16
        z.writestr(info,Path(f).read_bytes())
print('endpoint.zip',sha('endpoint.zip'))
