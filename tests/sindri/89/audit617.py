"""617: read-only audit of published PR86 per-message records.
No simulation, gate change, or target tuning. Quality is rounded to 0.1 dB.
Optional --targets prints public case/seed pairs for bounded diagnostic trace,
not a replacement acceptance panel."""
import argparse,collections,json,math,subprocess,re
from pathlib import Path
from decimal import Decimal

REPORT='8441166b4dd64f29d19ceba52734959649945981'
SOURCE='c742cd545d02e58e4d5e42a8aeceaa887a60440d'
DIR='third_party/m110-modem/results/'
CASES={'cochannel_sir_m6':2000,'cochannel_sir_p6':1000,'voice_sir_m25':2000,'no_interferer':200}

def read(root,name):
    return subprocess.check_output(['git','-C',str(root),'show',REPORT+':'+DIR+name],text=True)

def audit(root):
    old=json.loads(read(root,'4415_interference.json'));assert old['commit']==SOURCE
    rows=[json.loads(line) for line in read(root,'4415_interference_records.jsonl').splitlines()]
    assert len(rows)==sum(CASES.values())
    by={}
    for case,n in CASES.items():
        a=sorted((r for r in rows if r['case']==case),key=lambda r:r['seed'])
        assert [r['seed'] for r in a]==list(range(10001,10001+n))
        assert all(r['bits']==3600 and 0<=r['err']<=3600 and r['mode']=='75L' for r in a)
        z=dict(messages=len(a),bits=sum(r['bits'] for r in a),bit_errors=sum(r['err'] for r in a),
               messages_with_errors=sum(r['err']>0 for r in a),exact=sum(r['exact'] for r in a),
               sync=sum(r['sync'] for r in a),false_success=sum(bool(r['success'] and r['err']) for r in a))
        for k,v in z.items():assert old['cases'][case][k]==v,(case,k,v,old['cases'][case][k])
        z.update(success=sum(r['success'] for r in a),eom=sum(r['eom'] for r in a),
                 zero_error_rejected=sum(r['err']==0 and not r['success'] for r in a),
                 wrong_success_no_eom=sum(r['success'] and r['err']>0 and not r['eom'] for r in a),
                 wrong_good_bits=sum(r['err'] for r in a if r['success']),
                 success_not_exact=sum(r['success'] and not r['exact'] for r in a))
        print(case,json.dumps(z,sort_keys=True));by[case]=a
    return by

def q(row):return Decimal(row['quality_db'])
def voice(a):
    wrong=[r for r in a if r['success'] and r['err']]
    good=[r for r in a if r['exact']]
    assert len(wrong)==8 and len(good)==1990
    mx=max(map(q,wrong));mn=min(map(q,wrong))
    print('wrong quality range',str(mn),str(mx),'exact range',str(min(map(q,good))),str(max(map(q,good))))
    print('quantized cutoff losses',json.dumps(dict(
        below_max=sum(q(r)<mx for r in good),at_max=sum(q(r)==mx for r in good),
        at_or_below_max=sum(q(r)<=mx for r in good),
        range_inclusive=sum(mn<=q(r)<=mx for r in good),
        below_min=sum(q(r)<mn for r in good))))
    chosen=set();pairs=[]
    for r in wrong:
        # Closest rounded quality exact accepted control, deterministic ties.
        g=min((x for x in good if x['seed'] not in chosen),
              key=lambda x:(abs(q(x)-q(r)),x['seed']))
        chosen.add(g['seed']);pairs.append((r['seed'],g['seed']))
        assert len(r['rx_log'])>=1
        m=re.search(r'p=([\d.]+) p_block=([\d.]+) unreliable=([\de.+-]+)',r['rx_log'][-1])
        assert m
        p,pb,u=map(float,m.groups())
        print('wrong/control',r['seed'],r['err'],str(q(r)),g['seed'],str(q(g)),
              'p',p,'worst',pb,'unreliable',u,'no_excise_err',r['no_excise']['err'])
    return pairs

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--root',type=Path,default=Path.cwd())
    ap.add_argument('--targets',type=Path);a=ap.parse_args();pairs=voice(audit(a.root)['voice_sir_m25'])
    if a.targets:
        with a.targets.open('x') as f:json.dump(pairs,f)
