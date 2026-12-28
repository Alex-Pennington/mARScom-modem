"""Audit public #94 task and payload geometry. No modem runs or private data."""
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys

PINS = {
    'hour99.py':'1aad11b836c4e8ba990058a7e8878e94ca8c92306cf4e0b442664c0a522d5787',
    'job.yaml':'bb3cb04491f8245a8a7c8b0c3254778d7cd8a0efade7920c0f76574f1a730177',
}


def audit(root,summary,prior):
    for name,digest in PINS.items():
        assert hashlib.sha256((root/name).read_bytes()).hexdigest()==digest
    spec = importlib.util.spec_from_file_location('hour99',root/'hour99.py')
    h = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(h)
    tasks = re.findall(r'id: seg/(\w+)/(\d+), group: \w+, seed: (\d+), params: \{mode: (\w+), seg: (\d+)',(root/'job.yaml').read_text())
    expected = {(m,i) for m in h.MODES for i in range(60)}
    assert len(expected)==len(tasks)==5940
    for m,number,seed,mode,seg in tasks:
        assert m==mode and number==f'{int(seg):02}' and int(seed)==h.seed(m,int(seg))
        expected.remove((m,int(seg)))
    assert not expected
    short = set()
    for family in (h.SERIAL,h.APPC,h.APPD):
        nominal = actual = 0
        for mode in family:
            bits = h.bps(mode)*3600
            nominal += bits
            actual += 60*8*h.segment_bytes(mode)
            if 60*8*h.segment_bytes(mode)==bits:
                continue
            short.add(mode)
            assert bits==270000
            # Independent recurrence in time order. Check every byte after joining segments.
            stream = b''.join(h.payload(mode,i) for i in range(60))
            assert len(stream)==33720
            pattern = [1]*11
            for i in range(11,len(stream)*8):
                pattern.append(pattern[i-11]^pattern[i-9])
            for k,byte in enumerate(stream):
                for j in range(8):
                    assert (byte>>(7-j if mode.startswith('D') else j))&1==pattern[k*8+j]
        print(len(family),nominal,actual,nominal-actual)
    assert short=={'75L','75S','D0S','D0M','D0L'}
    print(sorted(short),len(stream)*8/75)
    raw = summary.read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='c8909626f35514e7c8873d320a9f8e41554de788191dc61984714f66822b8f9a'
    j = json.loads(raw)
    assert len(j['pins'])==1 and j['pins'][0]['modem_base']=='8441166b4dd64f29d19ceba52734959649945981'
    assert j['pins'][0]['modem_cand']=='10108a145847b6289dad0a79e87206e9a10f9016'
    assert j['segments_planned']==j['segments_accepted']==5940 and not j['refused']
    assert j['verdicts']==dict(identical=99,differs=0,failed=0,incomplete=0)
    modes = {m['mode']:m for m in j['modes']}
    assert len(modes)==len(j['modes'])==99 and set(modes)==set(h.MODES)
    # Validate v2 against its own digest. Compare coverage, never pool results.
    raw2 = prior.read_bytes()
    assert hashlib.sha256(raw2).hexdigest()=='4e6e2899a14d4edbcaddad91c30e696be47e63ed10d2defc246dd097dc309573'
    v2 = json.loads(raw2)
    assert v2['pins']==j['pins'] and not v2['refused']
    assert v2['segments_planned']==5940 and v2['segments_accepted']==5936
    assert v2['verdicts']==dict(identical=97,differs=0,failed=0,incomplete=2)
    assert len(v2['modes'])==99 and {m['mode'] for m in v2['modes']}==set(modes)
    gaps = {'75L':[11,27,30],'75S':[43]}
    for m in v2['modes']:
        missing = gaps.get(m['mode'],[])
        assert m['binaries']==modes[m['mode']]['binaries']
        assert m['missing_segments']==missing and not m['differ_segments'] and not m['failed_segments']
        assert m['accepted']==len(m['results_sha256'])==60-len(missing)
        assert m['verdict']==('incomplete' if missing else 'identical')
        for arm in ('base','cand'):
            row = m['arms'][arm]
            assert row['exact']==m['accepted'] and not row['failed_messages']
            assert all(row[k]==0 for k in ('wrong','failed','missing_bits','extra_bits'))
    print('v2 separately',v2['segments_accepted'],gaps)
    hashes = set()
    spec = (root/'job.yaml').read_text()
    rx = {'serial':'bM/bin/m110_lan','appc':'dsp/appc_rx','appd':'bM/bin/m110d_rx'}
    cpu = {k:[0.,0.] for k in rx}
    for name,m in modes.items():
        kind = h.receiver(name)
        assert m['receiver']==kind and m['accepted']==60 and m['verdict']=='identical'
        assert not any(m[k+'_segments'] for k in ('differ','failed','missing'))
        assert len(m['results_sha256'])==60
        for digest in m['results_sha256']:
            assert re.fullmatch('[0-9a-f]{64}',digest) and digest not in hashes
            hashes.add(digest)
        for i,arm in enumerate(('base','cand')):
            row = m['arms'][arm]
            assert row['exact']==60 and not row['failed_messages']
            assert all(row[k]==0 for k in ('wrong','failed','missing_bits','extra_bits'))
            digest, = m['binaries'][arm]
            assert f'build-{arm}/{rx[kind]}: "{digest}"' in spec
            cpu[kind][i] += row['cpu_s']
        assert (m['binaries']['base']!=m['binaries']['cand'])==(kind=='serial')
    print(len(hashes),'distinct result hashes')
    for f,t in cpu.items():
        print(f,*(round(c,1) for c in t))
    for name,i in [('75L',11),('75L',27),('75L',30),('75S',43)]:
        print(name,i,h.seed(name,i),modes[name]['results_sha256'][i][:12])


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    audit(*map(Path,sys.argv[1:]))
