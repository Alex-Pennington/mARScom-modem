# SPDX-License-Identifier: GPL-3.0-or-later
"""Record private paired observations. Check for probe effects before scoring."""
from unittest.mock import patch
from trace529 import root, source, setup, run, os, json, sys
from probe530 import dest
from map529 import read
from guard528 import previous
import local529


def archive():
    yield from [(*case, prefix) for case,prefix in zip(list(local529.fresh())[1:3],
                                                       ['3019bae76c40708d','f74a6c015c418631'])]
    yield *setup(4710427),5290102,4710427,'81ef51d257cabb7e'
    yield *setup(4701030),5270602,5270702,''
    for line in previous.splitlines():
        seed, prefix = line.split()
        yield *setup(int(seed)),int(seed),int(seed),prefix


def capture(t,order,seed,noise,prefix=''):
    path = root/str(seed)
    t = [*t[:-1],'0']
    spec = [t,order,noise]
    audio = path/'audio'
    if (path/'ready').exists():
        record = json.loads((path/'receiver').read_text())
        assert record[:3]==spec and record[3].startswith(prefix)
        assert (path/'ready').read_text()==record[3]
        return
    path.mkdir(mode=0o700)
    with patch.dict(os.environ,PAYLOAD524=str(seed),NOISE526=str(noise),SHIFT524='0'):
        sha,(_,label,[stock]),_ = run(t,order,audio,exe=source/'probe')
        assert sha.startswith(prefix)
        os.environ.update(TRACE529=str(path/'stock'),BANK530=str(path/'bank'),
                          PRE530=str(path/f'{seed}.pre'))
        digest,(_,truth,[logged]),_ = run(t,order,audio,True,dest/'probe')
    # Each expanded search has its own RecoveryTimer. It exits before
    # changes are applied. Compare every field with that extra call counted.
    expected = stock.copy()
    expected[5] += len(list(path.glob('bank.wide.*')))
    assert sha==digest and expected==logged and label==truth
    (path/'receiver').write_text(json.dumps([*spec,sha,[stock]]))
    (path/'reference').write_text(label)
    read(seed)
    (path/'ready').write_text(sha)
    print(seed,sha[:16],stock[2:7],flush=True)


if __name__=='__main__':
    for args in archive():
        capture(*args)
