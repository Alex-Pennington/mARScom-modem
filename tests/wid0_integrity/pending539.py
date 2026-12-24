# SPDX-License-Identifier: GPL-3.0-or-later
"""Confirm why a correct weak word was never committed. Log only."""
import json
import os
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from clock537 import run, change, compile_probe, root
from suffix532 import dest

OUT = Path('pending539')


def main():
    OUT.mkdir(mode=0o700,exist_ok=True)
    if not (OUT/'probe').exists():
        for name in ('m110d','channel'):
            shutil.copytree(dest/name,OUT/name,dirs_exist_ok=True)
        shutil.copyfile(dest/'bench.cpp',OUT/'bench.cpp')
        header = OUT/'m110d/appd_walsh.h'
        key = '        if (weak_block && (r.blocks_decoded == 0 || !pending.empty())) break;'
        header.write_text(change(header.read_text(),key,r'''
        if(weak_block && !pending.empty())
            std::fprintf(stderr,"held539 %ld %.12g %zu %d\n",
                         (pos-in.start_sym)/(nsym*kWalshLen),bq,pending.size(),int(alt_wins));
''' + key))
        compile_probe(OUT)
    s = 5370505
    p = root/str(s)
    t,order,seed,digest,[stock] = json.loads((p/'receiver').read_text())
    saved = Path('mix535/2')/str(s)
    sha,options,expected = json.loads((saved/'validated').read_text())
    assert digest==sha and list(options)==['2']
    old,pick,ok,_ = options['2']
    assert ok
    with TemporaryDirectory(dir=OUT) as tmp:
        with patch.dict(os.environ,PAYLOAD524=str(s),NOISE526=str(seed),SHIFT524='0',
                        VERIFY530_2=str(old),PATCH530_2=str(pick),WEAK532_2='1',
                        TRACE529=str(Path(tmp)/'grid')):
            tag,(_,_,[out]),logs = run(t,order,p/'audio',True,OUT/'probe')
        assert digest==tag and expected==out and out==stock
        for i in range(3):
            assert (saved/f'resume.{i}').read_bytes()==(Path(tmp)/f'grid.{i}').read_bytes()
        event, = [x for x in logs if x.startswith('held539 ')]
        print(event)


if __name__=='__main__':
    main()
