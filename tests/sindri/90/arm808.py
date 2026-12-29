"""Offline 150S scoring after independent authentication of accepted receipts."""
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import sys

from arm695 import report, verify

PINS = {
    'core.py': '2354324ab8ecaeb9c663031332b39dc9a46ced3e185b98884c632ff48e6e4871',
    'verify.py': '81a4531e185b8670c0baf8a9f0331cd4a42c607c00739b1b6d5079029b58bddd',
}
EXPECTED = {'smoke':8080000,
            **{f'rep/{i}':(8030101 if i<4 else 8070101)+i%4 for i in range(8)},
            **{f'fresh/{i}':8080101+i for i in range(24)}}


def score(row):
    s = row['score']
    m = Counter(rows=1,gain=s['gain'],loss=s['loss'],new_bits=s['new_bits'],
                improved_seeds=s['gain'],worse_seeds=s['loss'])
    for side in ('stock','trial'):
        h = row[side]['header']
        for key in ('exact','wrong','errors'):
            m[side+'_'+key] = s[side][key]
        m[side+'_bad_records'] = len(s[side]['bad'])
        m[side+'_rejected'] = 1-int(h['stream_ok'])
        m[side+'_stream_cpu'] = float(h['cpu_stream'])
        m[side+'_file_cpu'] = float(h['cpu_whole'])
    m['new_wrong'] = int(s['trial']['wrong'] and not s['stock']['wrong'])
    m['file_exact'] = int(h['whole_exact'] == h['whole_ok'] == '1')
    m['file_wrong'] = int(h['whole_ok']=='1' and h['whole_exact']=='0')
    return m


def passes(groups):
    for cohort in ('rep','fresh'):
        size = 8 if cohort=='rep' else 24
        for arm in ('intact','noise','pure'):
            c = groups[cohort+'/'+arm]
            if c['rows']!=size or any(c[k] for k in ('loss','new_bits','trial_wrong','trial_bad_records')):
                return False
            if arm!='noise' and (c['trial_exact']!=size or c['stock_exact']!=size):
                return False
    return groups['fresh/noise']['gain']>0


def main(source,root):
    for name,pin in PINS.items():
        if hashlib.sha256((source/name).read_bytes()).hexdigest()!=pin:
            raise ValueError('source mismatch')
    if {p.parent.relative_to(root).as_posix() for p in root.rglob('result.json')}!=set(EXPECTED):
        raise ValueError('need all 33 canonical results')
    groups = defaultdict(Counter)
    peaks = Counter()
    for task,seed in EXPECTED.items():
        d = verify(source,root/task,task,seed)
        if task=='smoke':
            continue
        cohort = task.split('/')[0]
        peaks[cohort] = max(peaks[cohort],d['peak_kib'])
        for row in d['rows']:
            m = score(row)
            groups[cohort+'/'+row['label']].update(m)
            if cohort=='fresh' and row['label']=='noise':
                groups['fresh/sigma'+str(28000+2000*((seed-8080101)//8))].update(m)
    print(json.dumps({k:report(c,peaks[k.split('/')[0]]) for k,c in groups.items()},indent=2))
    if not passes(groups):
        raise SystemExit('150S screen failed')


if __name__=='__main__':
    main(*(Path(v).resolve() for v in sys.argv[1:]))
