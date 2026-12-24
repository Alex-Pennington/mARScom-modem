# SPDX-License-Identifier: GPL-3.0-or-later
"""Observe 5370505 B3 inside the original second weak stop. No parser change."""
from noise537 import (DEST, Path, json, os, patch, shutil, sha256, change, root,
                      run, compile_probe, TemporaryDirectory, grid, np)
from transfer536 import passes

OUT = Path('shadow540')
S = 5370505


def build():
    OUT.mkdir(mode=0o700,exist_ok=True)
    h = 'm110d/appd_walsh.h'
    src = (DEST/h).read_text()
    key = '        if (weak_block && (r.blocks_decoded == 0 || !pending.empty())) break;'
    start = src.index('        // D.5.3.3.2 load',src.index(key))
    stop = src.index('        const auto middle529=refined;',start)
    # Reuse only the pure first/refined calculations over the completed
    # observation arrays. Never advance pos or reach recovery or patch hooks.
    part = src[start:stop].replace('return;', 'std::abort();')
    part = part.replace('r.payload_skip_reason = "puncture length mismatch"; ','')
    assert 'pos ' not in part and 'pending' not in part and 'r.' not in part
    body = change(src,key,'''
        if(weak_block && !pending.empty() && std::getenv("SHADOW540")){
            if(ip->input_bits!=40 || (pos-in.start_sym)/(nsym*kWalshLen)!=3 ||
               pending.size()!=40 || r.blocks_decoded!=2)std::abort();
            const auto saved540=pending;
            const auto bits540=outbits;
            const auto end540=accepted_end;
''' + part + r'''
            grid529(in,pos,recovery_timing,v,refined,refined,bq,alt_wins);
            if(saved540!=pending || bits540!=outbits || accepted_end!=end540)std::abort();
            std::fprintf(stderr,"shadow540 %.12g %zu %d\n",bq,pending.size(),int(alt_wins));
        }
''' + key)
    if not (OUT/'probe').exists():
        for name in ('m110d','channel'):
            shutil.copytree(DEST/name,OUT/name,dirs_exist_ok=True)
        shutil.copyfile(DEST/'bench.cpp',OUT/'bench.cpp')
        (OUT/h).write_text(body)
        compile_probe(OUT)
    assert (OUT/h).read_text()==body


def capture():
    build()
    p = root/str(S)
    t,order,seed,digest,[stock] = json.loads((p/'receiver').read_text())
    saved = Path('mix535/2')/str(S)
    sha,options,expected = json.loads((saved/'validated').read_text())
    assert sha256((p/'audio').read_bytes()).hexdigest()==digest==sha==(p/'ready').read_text()
    assert list(options)==['2'] and stock==expected and not stock[2] and stock[4]==2
    old,pick,ok,_ = options['2']
    assert ok
    dest = OUT/str(S)
    dest.mkdir(exist_ok=True)
    for part in (-2,-1,0,1):
        env = dict(PAYLOAD524=str(S),NOISE526=str(seed),SHIFT524='0',PART537=str(max(-1,part)))
        if part!=-2:
            env.update(VERIFY530_2=str(old),PATCH530_2=str(pick),WEAK532_2='1',SHADOW540='1')
        with TemporaryDirectory(dir=OUT) as tmp:
            base = Path(tmp)
            with patch.dict(os.environ,**env,TRACE529=str(base/'grid')):
                tag,(_,_,[out]),logs = run(t,order,base/'audio',False,OUT/'probe')
            assert digest==tag and out==stock
            if part<0:
                for i in range(3):
                    original = p/f'stock.{i}' if part==-2 else saved/f'resume.{i}'
                    assert original.read_bytes()==(base/f'grid.{i}').read_bytes()
            if part==-2:
                assert not (base/'grid.3').exists()
                continue
            event, = [x for x in logs if x.startswith('shadow540 ')]
            assert event.split()[1:]==['0.232213437641','40','1']
            (base/'grid.3').replace(dest/f'part{part}.3')
    obs,a,b = [grid(S,3,OUT,f'part{j}') for j in (-1,0,1)]
    np.testing.assert_allclose(obs.y,a.y+b.y,rtol=0,atol=1e-12)
    assert obs.lag and all(passes(S,3,OUT,'part-1')==passes(S,3,OUT,f'part{j}') for j in (0,1))
    (dest/'ready').write_text(digest)
    print(event,'lag',obs.lag,'prior grids, digest, stock and decomposition verified')


if __name__=='__main__':
    capture()
