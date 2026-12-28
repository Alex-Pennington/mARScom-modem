"""Verify selected clean wrongs separately from rejected probe overlaps."""
import json
from pathlib import Path
import sys

from dip665 import CASES, require


def check(lines):
    rows = list(map(json.loads,lines))
    require(len(rows)==len({r['pcm'] for r in rows})==12,'coverage')
    for i,((task,seed),errors) in enumerate(zip(CASES,[142,147,128],strict=True)):
        for r,arm in zip(rows[4*i:4*i+4],['full','short','dip','probe'],strict=True):
            require((r['task'],r['seed'],r['label'])==(task,seed,arm),'enrollment')
            e = r['whole']
            require(e==r['stream'] and e['detected']=='12800US' and e['compared']==0,
                    'event or path difference')
            require(not any(e['erased']) and not e['sign_errors'] and e['probes']>0,'probe')
            require(e['clean']==(e['eom'] and min(e['snr'])>=25),'quality')
            if arm=='probe':
                require(r['start']==21960 and not e['clean'] and not e['eom']
                        and e['bits']==4608 and e['snr'][0]<0,'probe overlap')
            else:
                require(e['clean'] and e['eom'] and e['bits']==(960 if arm=='short' else 1920),
                        'endpoint')
                if arm=='dip':
                    require(r['start']==18316 and e['by_frame']==[errors,0] and
                            e['errors']==errors and not e['exact'] and
                            abs(e['snr'][0]-[48.58,49.47,25.78][i])<.011,'data damage')
                else:
                    require(e['exact'] and not e['errors'],'valid control')
    print('665: each path had six valid exacts, three clean wrongs and three non-EOM rejections')


if __name__=='__main__':
    check(Path(sys.argv[1]).read_text().splitlines())
