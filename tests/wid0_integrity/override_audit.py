# SPDX-License-Identifier: GPL-3.0-or-later
"""Independent labels and forced all-arm replay of each actual override."""
import delay_trace as d
from override_trace import *
import os,sys
def audit(row):
    t,m,result,events=row
    if any(a!=b for i,a,b,*_ in events):assert list(map(list,d.run(t,m,'01248',False)[0]))==result
    cmd=['delay-test/check',str(t[0]),'short',*map(str,t[1:])]
    out=subprocess.run(cmd,env=dict(os.environ,CHANNEL=m,ARMS='0'),capture_output=True,text=True,check=True)
    truth=out.stdout.splitlines()[0]
    if m=='dual':
        native=subprocess.run(['scratch/b2',*cmd[1:]],capture_output=True,text=True,check=True)
        ref,meta,got=native.stdout.splitlines()
        q=out.stdout.splitlines()[1].split(' ')
        assert ref==truth and meta.split()[3]==q[5] and got==q[-1]
    bits=''.join(format(x,'08b') for x in bytes.fromhex(truth+'4b65a5b2'))
    bits+='0'*(-len(bits)%40)
    findings=[]
    for i,a,b,tr,x,y,mask in events:
        assert 0<=i<len(bits)//40 and m!='null'
        ref=sum(int(bits[40*i+(j+6)%40])<<j for j in range(40))
        findings.append([i,(a^ref).bit_count(),(b^ref).bit_count(),tr,x,y,mask,a!=b])
    return t,m,findings
if __name__=='__main__':
    rows=list(map(json.loads,open(sys.argv[1])))
    assert len({(*t,m) for t,m,r,e in rows})==len(rows)==320
    selected=[row for row in rows if row[3]]
    with concurrent.futures.ThreadPoolExecutor(5) as pool:
        for row in pool.map(audit,selected):print(json.dumps(row),flush=True)
