"""I16: replay the 110A post-feed content check on new 1200S paired controls."""
from pathlib import Path
import runpy
import sys

import prefix662
from shift656 import replace_once
from survey654 import require

SEEDS = (6740101,6740102)
OBSERVER = """
import numpy as np
from scipy.signal import resample_poly
sys.path.insert(0,str(check_dir/'tools'))
import content_check as cc
checks = []
def observe(raw,r):
    e, = r['stream']
    payload = bytes.fromhex(e['hex'])
    assert e['ok'] and payload in (short,long)
    x = resample_poly(np.frombuffer(raw,dtype='<i2').astype(float),8000,48000)
    x = np.clip(np.round(x),-32768,32767).astype(np.int16)
    rec = dict(start_s=None,mode=a.mode,offset_hz=0.0)
    conf = {'bin-dir':str(check_dir)}
    seen_check = {}
    def score(data):
        return cc.content_check(conf,x,rec,data,0.0,len(x)/8000,
                                cache=seen_check,sr=8000)
    c = score(payload)
    assert c.get('exit')==0 and len(seen_check)==1,c
    # Data mismatch control on the very same decoded audio. No second decode.
    changed = score(bytes([payload[0]^1])+payload[1:])
    assert not cc.is_real(changed) and len(seen_check)==1
    checks.append(dict(n=len(payload),sequence=e['sequence'],eom=e['eom'],
                       verdict=c['verdict'],real=cc.is_real(c),verified=c.get('verified_bytes'),
                       blocks=len(c['blocks']),tail=c.get('tail'),control=changed['verdict']))
"""


def run(repo,job,bundle,checker):
    for dep in ("m110a_rx","modem_tx_wav","reencode_check.py","tools/content_check.py"):
        require((checker/dep).is_file(), "missing "+dep)
    driver = runpy.run_path(str(Path(__file__).with_name('prefix662-fixed.py')))
    exp = "check_dir=Path("+repr(str(checker))+")\n"+OBSERVER+prefix662.EXPERIMENT
    exp = replace_once(exp,'        seen[raw] = r','        observe(raw,r)\n        seen[raw] = r')
    exp = replace_once(exp,'print(json.dumps(result))','print(json.dumps(dict(result,checks=checks)))')
    old = prefix662.SEEDS,prefix662.EXPERIMENT
    try:
        prefix662.SEEDS,prefix662.EXPERIMENT = SEEDS,exp
        driver['fixed'](repo,job,bundle)
    finally:
        prefix662.SEEDS,prefix662.EXPERIMENT = old


if __name__=='__main__':
    run(*(Path(p).resolve() for p in sys.argv[1:]))
