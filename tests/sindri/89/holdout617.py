"""Disjoint bounded transfer of least aggressive clip (96) from 617.
No retuning. Two SIRs and no-interferer on four prospective seeds.
Require cap127 reencode identity, no exact codeword losses, a fresh wrong
native accepted codeword to become exact with same marker. No delivery
promotion even if the code-order shadow qualifies.
"""
import argparse,json,subprocess
from pathlib import Path
from trace617 import decode,metrics
SEEDS=(6171101,6171102,6171103,6171104)
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--exe',type=Path,required=True);ap.add_argument('--clip',type=Path,required=True)
    ap.add_argument('--out',type=Path,required=True);a=ap.parse_args()
    out=a.out.resolve();out.mkdir(parents=True,exist_ok=False)
    with (out/'records.jsonl').open('x') as f:
        for seed in SEEDS:
            for sir in (None,-25,-28):
                p=out/f'{seed}-{sir}.bin';row,stdout,stderr=decode(a.exe.resolve(),seed,sir is not None,p,sir)
                m=metrics(p,seed,int(row['success']))
                q=subprocess.check_output([str(a.clip.resolve()),str(p)],text=True)
                arms={}
                for line in q.splitlines():
                    t=line.split();arms[int(t[2])]=dict(zip(('n','nt','native_d','truth_d','eom','metric_delta'),map(int,t[3:])))
                assert arms[127]['native_d']==0
                result=dict(seed=seed,sir=sir,reported=row,metrics=m,base=arms[127],clip96=arms[96])
                f.write(json.dumps(result)+'\n');f.flush()
                print(seed,sir,row['err'],row['success'],result['base'],result['clip96'],flush=True)
