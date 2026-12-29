"""Apply the frozen #95 replay outside its position grid. No dispatch or tuning."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import subprocess
import sys
import tarfile

from arm695 import PINS, verify, score

PIN = '8441166b4dd64f29d19ceba52734959649945981'
WORK = '18d28ef36d3f93a9c20af316b9c6d1586dfb3791'
PREFIX = 'workloads/marscom-modem/sindri-300s-interval-arm64/'
HASHES = dict(PINS, **{
    'task.py':'e21ef855669f85d1caf762555bbf5a5c393fc24a95949b20a384295a1aa20031',
    'observe.py':'8e3bfaf213aa37eaca8c6c73ad7bc548c8aa13f46299139188cfcf509394e1a3'})
CASES = {'early':(7810101,900,-14400), 'late':(7810102,9000,57600)}


def build(modem,cluster,root,cases):
    for name,pin in HASHES.items():
        data=subprocess.check_output(['git','-C',cluster,'show',WORK+':'+PREFIX+name])
        assert sha256(data).hexdigest()==pin
        if name=='core.py':
            data+=('\nJOBS.update('+repr(cases)+')\n').encode()
        (root/name).write_bytes(data)
    with subprocess.Popen(['git','-C',modem,'archive',PIN,'third_party/m110-modem'],
                          stdout=subprocess.PIPE) as proc:
        with tarfile.open(mode='r|',fileobj=proc.stdout) as t:
            t.extractall(root,filter='data')
        assert proc.wait()==0
    src=root/'third_party/m110-modem'
    subprocess.run([sys.executable,'-I',root/'observe.py'],cwd=src,check=True)
    marker='cat.insert(cat.end(), b.data.begin(), b.data.end());'
    s=(src/'test/rx/stream_vs_whole.cpp').read_text()
    assert s.count(marker)==1
    (src/'test/rx/observe.cpp').write_text(s.replace(marker,marker+r'''
        printf("raw="); for (auto v : b.data) printf("%02x", unsigned(v)); printf("\n");'''))
    for name,unit in [('tx','tx/modem_tx_wav.cpp'),('rx','rx/observe.cpp')]:
        subprocess.run(['g++','-O2','-std=c++17','-ffp-contract=off','-pthread','-I.','-Isrc',
                        '-D_USE_MATH_DEFINES',f'api/modem_{name}.cpp','test/'+unit,
                        '-o',root/name],cwd=src,check=True)


def run(root,cases):
    for name,(seed,sigma,shift) in cases.items():
        folder=root/name
        folder.mkdir()
        subprocess.run([sys.executable,'-I',root/'task.py','--task-id',name,'--seed',str(seed),
                        '--attempt-dir',folder,'--work-dir',folder],check=True,timeout=450)
        d=verify(root,folder,name,seed)
        for row in d['rows']:
            r=row['result']
            h=row['header']
            print(seed,sigma,shift,row['label'],h['stream_ok'],r['stock_bits'],r['shadow_bits'],
                  r['new_bits'],r['shadow_end'],r['bad_records'],r['actions'],
                  h['whole_ok'],h['whole_exact'],flush=True)
        print(json.dumps(score(d),sort_keys=True),flush=True)
        yield d


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        root=Path(tmp)
        build(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve(),root,CASES)
        for result in run(root,CASES):
            pass
