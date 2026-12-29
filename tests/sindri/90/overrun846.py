"""Verify native acceptance, excess bytes at record creation, and marker errors."""
import json
from pathlib import Path
from random import Random
import sys

from check683 import require

MARK = bytes.fromhex('d2a6a54d')


def distance(x,y):
    return sum((a^b).bit_count() for a,b in zip(x,y,strict=True))


def check(row,truth):
    h = row['header']
    stream = bytes.fromhex(row['paths']['stream'])
    file = bytes.fromhex(row['paths']['whole'])
    records = row['records']
    data = bytearray()
    passed = []
    extra = [0,0]
    for r,s in zip(records,row['blocks'],strict=True):
        i,start,stop,eof,mmse,scored,flag = map(int,r[:7])
        span,low,q,floor = map(float,r[11:])
        require((i,start,eof,mmse,scored,low,floor)==
                (len(passed),len(data),int(i==11),0,1,1.5,.5),'record')
        data.extend(bytes.fromhex(s))
        require(stop==len(data) and flag==(span>=low and q>=floor),'bytes and flag')
        passed.append(flag)
        extra[eof] += max(0,stop-max(start,len(truth)))
    require(data==stream and all(passed)==int(h['stream_ok']),'acceptance')
    def inspect(k,x):
        ok = int(h[k+'_ok'])
        marker = int(h['seq_'+k[0]])
        require((len(x),marker) in ((239,1),(270,0)) and int(h[k+'_eom'])==marker,'marker')
        return ok,len(x),distance(x[:239],truth),distance(x[239:243],MARK) if not marker else None
    fields = inspect('stream',stream),inspect('whole',file)
    if row['label'] in ('full','dip'):
        require(fields==((1,239,0,None),)*2,'control')
    print(row['label'],*fields,'excess',extra,'failed',
          [i for i,f in enumerate(passed) if not f],'q10',records[10][-2],
          'stock end',row['result']['stock']['end'],'original',row['result']['original']['end'])


if __name__=='__main__':
    for i in (0,13):
        d = json.loads((Path(sys.argv[1])/'fresh'/str(i)/'result.json').read_text())
        require(d['seed']==7970101+i and d['task']==f'fresh/{i}','identity')
        print(d['task'])
        for r,name in zip(d['rows'],('full','step','ramp','dip'),strict=True):
            require(name==r['label'],'arm')
            check(r,Random(d['seed']).randbytes(240)[:239])
