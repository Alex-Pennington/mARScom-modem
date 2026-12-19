"""Exercise all three codecs and reject synthetic data submitted as bench evidence."""
import json
from pathlib import Path
import sys
import tempfile

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import air

build = Path(sys.argv[1]).resolve()
assert len(air.MODES)==99 and sum(m.startswith('C') for m in air.MODES)==31
assert air.errors(b'aa',b'ab') == (1,2)
assert air.errors(b'abc',b'a') == (2,16)
with tempfile.TemporaryDirectory() as t:
    folder = Path(t)/'plan'
    air.prepare(build,folder,'ci',39,['1200S','C3200S','D3S'],1,600)
    report = air.score(build,folder,None,True)
    out = build/'dsp/preflight'
    out.mkdir(exist_ok=True)
    (out/'report.json').write_text(json.dumps(report,indent=2))
    assert report['passed'] and report['source']=='preflight' and len(report['groups'])==6,report
    first = json.loads((folder/'plan.json').read_text())['cases'][0]
    meta = dict(path='on-air',A='left',B='right',conditions='test',station_log='mock',utc_start='test',
                plan_sha256=air.digest(folder/'plan.json'),bursts={})
    log = folder/'bench.json'
    log.write_text(json.dumps(meta))
    assert not air.score(build,folder,folder)['complete']
    sha = first['tx_sha256']
    meta['bursts'][first['id']] = dict(offset_s=0,tx_sha256=sha,rx_sha256=sha)
    log.write_text(json.dumps(meta))
    try:
        air.score(build,folder,folder)
    except ValueError as exc:
        assert 'loopback' in str(exc)
    else:
        raise AssertionError('loopback accepted')
    rx = Path(t)/'rx'
    rx.mkdir()
    silent = rx/(first['id']+'.wav')
    air.wavfile.write(silent,8000,air.np.zeros(8000,dtype='<i2'))
    meta['bursts'][first['id']]['rx_sha256'] = air.digest(silent)
    (rx/'bench.json').write_text(json.dumps(meta))
    result = air.score(build,folder,rx)
    assert not result['complete'] and result['bursts'][0]['status']=='lost'
    assert result['groups']['1200S-AB']['sync_failures']==1
