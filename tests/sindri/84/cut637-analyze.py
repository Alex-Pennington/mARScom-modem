#!/usr/bin/env python3
"""Check 637 private native/trace JSONL; print aggregate evidence only."""
import argparse
import hashlib
import json
from pathlib import Path

from cut637 import SEEDS, MODES, digest, identity, score, wav_read


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('records',type=Path)
    args=p.parse_args()
    rows=[json.loads(x) for x in args.records.read_text().splitlines()]
    expected={(s,m,a) for s in SEEDS for m in MODES for a in ('full','cut','short')}
    expected|={(SEEDS[0],'null','silence'),(SEEDS[1],'null','noise')}
    actual={(r['seed'],r['mode'],r['arm']) for r in rows}
    assert len(rows)==len(actual) and actual<=expected
    identities=sum(identity(r['ml'])==identity(r['trace']) and r['native_trace_identity'] for r in rows)
    assert identities==len(rows)
    assert len({r['pcm_sha'] for r in rows})==len(rows)
    pcm_by_case={}
    for r in rows:
        seed,mode,arm=r['seed'],r['mode'],r['arm']
        pcm=wav_read(args.records.parent/f'{seed}-{mode}-{arm}'/'input.wav')
        assert digest(pcm)==r['pcm_sha'] and len(pcm)==2*r['frames']
        pcm_by_case[seed,mode,arm]=pcm
        truth=b'' if mode=='null' else hashlib.shake_256(f'sindri-637/{seed}/{mode}'.encode()).digest(512)
        if arm=='short':truth=truth[:256]
        assert digest(truth)==r['payload_sha']
        assert all(score(r[path],truth)==r[path+'_score'] for path in ('mf','ml'))
        assert score(r['trace'],truth)==r['ml_score']
    lookup={(r['seed'],r['mode'],r['arm']):r for r in rows}
    paircheck=0
    for seed in SEEDS:
        for mode in MODES:
            k=(seed,mode,'cut')
            if k not in lookup or (seed,mode,'full') not in lookup:continue
            full=lookup[seed,mode,'full'];cut=lookup[k]
            assert cut['frames']==full['frames'] and cut['payload_sha']==full['payload_sha']
            assert cut['source_sha']==full['pcm_sha'] and cut['pcm_sha']!=full['pcm_sha']
            i=2*cut['cut_at']
            assert i>0
            a,b=pcm_by_case[seed,mode,'full'],pcm_by_case[k]
            assert a[:i]==b[:i] and not any(b[i:]) and a!=b
            paircheck+=1
    def false_complete(r,path):
        return any(s['length']>0 and s['complete'] and s['accepted'] is True for s in r[path+'_score'])
    def val_message(r,path):
        s=r[path+'_score']
        return len(s)==1 and all(s[0][k] is True for k in ('exact','accepted','complete','eom'))
    def mt(r,tag):return [t for t in r['trace']['trace'] if t['tag']==tag]
    print('coverage',len(rows),'of',len(expected),'unique hashes',len(rows),'native/trace identities',identities,'cut/full hashes',paircheck)
    for mode in MODES:
        rs=[r for r in rows if r['mode']==mode and r['arm']=='cut']
        for r in rs:
            native=mt(r,'L637NATIVE');host=mt(r,'L637HOST');close=mt(r,'L637CLOSE')
            last=[v for v in mt(r,'L637WIRE') if v['ord'] in (2,4)]
            print('cut',r['seed'],mode,'MF',r['mf_score'],'ML',r['ml_score'],
                  'raw end (seq/detected/success/bytes)',[(v['seq'],v['detected'],v['ok'],v['bytes']) for v in native],
                  'host end',[(v['ok'],v['state'],v['bytes'],v['cut'],v['below']) for v in host],
                  'wire last',[(v['ord'],v['len'],v['verdict'],v['state']) for v in last],
                  'verdict/last',[(v['verdict'],v['last']) for v in close],
                  'terminal block',[(b[1],b[4],b[5],b[6]) for b in r['ml']['blocks'][-1:]])
    positives=[r for r in rows if r['arm'] in ('full','short')];cuts=[r for r in rows if r['arm']=='cut'];nulls=[r for r in rows if r['mode']=='null']
    for path in ('mf','ml'):
        print(path,'positive exact+accepted+complete+true EOM',sum(val_message(r,path) for r in positives),'of',len(positives),
              'cut false-complete',sum(false_complete(r,path) for r in cuts),'of',len(cuts),
              'cut accepted prefix irrespective of complete',sum(any(s['accepted'] is True and s['length']>0 for s in r[path+'_score']) for r in cuts),
              'null delivery',sum(any(s['length']>0 for s in r[path+'_score']) for r in nulls),'of',len(nulls),
              'cut wrong overlap bits',sum(s['overlap_errors'] for r in cuts for s in r[path+'_score']))
    for name in ('ml','trace'):
        print(name,'fallbacks',sum(r[name]['fallback'] for r in rows),'forced',sum(r[name]['forced'] for r in rows),
              'drops',sum(r[name]['drops'] for r in rows),'starved cases',sum(r[name]['clock']['starved']>0 for r in rows),
              'max wake us',max(r[name]['clock']['max_wake_us'] for r in rows),
              'max lag us',max(r[name]['clock']['max_lag_us'] for r in rows))
    print('coverage_complete',actual==expected)
    assert actual==expected
    assert all(val_message(r,path) for r in positives for path in ('mf','ml'))
    assert all(not any(s['length']>0 for s in r[path+'_score']) for r in nulls for path in ('mf','ml'))

if __name__=='__main__':main()
