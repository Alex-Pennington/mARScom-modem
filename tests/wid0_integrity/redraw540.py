# SPDX-License-Identifier: GPL-3.0-or-later
"""Conditional noise stress test, not live decoding. Keep preamble, entry
receiver state, earlier blocks and simulator fade fixed. Recompute target
tracking, native passes and all six projected lists. Stop before any commit.
Four fresh noise streams on each of two disputed blocks and an adjacent
positive control. Reject standalone use on one false 539 acceptance.
"""
from shadow540 import (DEST, Path, json, os, patch, shutil, sha256, change, root,
                       run, compile_probe, TemporaryDirectory, grid, np, passes, S)
from consensus540 import score, receiver, audit, reference

OUT = Path('redraw540')
CASES = [(S,3,5401001),(5370503,4,5402001),(5370503,3,5403001)]


def build():
    OUT.mkdir(mode=0o700,exist_ok=True)
    h = 'm110d/appd_walsh.h'
    cpp = (DEST/'bench.cpp').read_text()
    cpp = change(cpp,'    parts537[1] = to_baseband(clean,kSampleRate,4);',r'''
    if(setenv("NOISE526",std::getenv("DRAW540"),1))std::abort();
    appe::Stats fresh540;
    auto fresh=appe::apply(burst(payload,0),kSampleRate,cfg,fresh540);
    if(fresh.size()!=audio.size() || fresh540.noise_var!=stats.noise_var)std::abort();
    parts537[1]=to_baseband(fresh,kSampleRate,4);''')
    src = (DEST/h).read_text()
    key = '        const double recovery_timing = tau;'
    src = change(src,key,key+'''
        const bool target540=(pos-in.start_sym)/(40*kWalshLen)==std::atoi(std::getenv("BLOCK540"));
        if(target540)channel537=1;''')
    key = '        if (weak_block && (r.blocks_decoded == 0 || !pending.empty())) break;'
    src = change(src,key,key.replace('if (','if (!target540 && '))
    src = change(src,'    channel537=std::atoi(std::getenv("PART537"));',
                 '    // Preserve the active observation stream.')
    key = '            grid529(in,pos-nsym*kWalshLen,recovery_timing,v,middle529,refined,bq,alt_wins);'
    src = change(src,key,key+'\n        if(target540)break;')
    # Preamble lookup must always see the original stream, even if first
    # called during target recovery or grid construction.
    rx = 'm110d/appd_rx.h'
    key = '    int recovery_path_delay() const {'
    code = change((DEST/rx).read_text(),key,key+'''
        struct Restore540 {int old; ~Restore540(){channel537=old;}} saved{channel537};
        channel537=-1;''')
    files = {h:src,rx:code,'bench.cpp':cpp}
    if not (OUT/'probe').exists():
        for name in ('m110d','channel'):
            shutil.copytree(DEST/name,OUT/name,dirs_exist_ok=True)
        for name,data in files.items():
            (OUT/name).write_text(data)
        compile_probe(OUT)
    assert all((OUT/n).read_text()==v for n,v in files.items())


def generate(s,i,first):
    p = root/str(s)
    t,order,original,digest,[stock] = json.loads((p/'receiver').read_text())
    assert digest==sha256((p/'audio').read_bytes()).hexdigest()
    z,base,band,d,f = receiver(s,i)
    env = dict(PAYLOAD524=str(s),NOISE526=str(original),SHIFT524='0',BLOCK540=str(i))
    if s==S:
        saved = Path('mix535/2')/str(s)
        sha,opts,expected = json.loads((saved/'validated').read_text())
        old,pick,ok,_ = opts['2']
        assert sha==digest and expected==stock and ok
        env.update(VERIFY530_2=str(old),PATCH530_2=str(pick),WEAK532_2='1')
    for seed in [original,*range(first,first+4)]:
        file = OUT/f'{s}_{i}_{seed}.npz'
        if seed!=original and file.exists():
            with np.load(file) as data:
                assert str(data['digest'])==digest
            continue
        with TemporaryDirectory(dir=OUT) as tmp:
            folder = Path(tmp)
            sub = folder/str(s)
            sub.mkdir()
            with patch.dict(os.environ,**env,TRACE529=str(sub/'grid'),DRAW540=str(seed)):
                tag,_,_ = run(t,order,folder/'audio',False,OUT/'probe')
            assert tag==digest
            for j in range(i):
                prior = saved/f'resume.{j}' if s==S else p/f'stock.{j}'
                assert prior.read_bytes()==(sub/f'grid.{j}').read_bytes()
            path = sub/f'grid.{i}'
            if seed==original:
                prior = Path('shadow540')/str(s)/'part-1.3' if s==S else p/f'stock.{i}'
                assert prior.read_bytes()==path.read_bytes()
                print(s,i,'original grid exact',flush=True)
                continue
            m = grid(s,i,folder,'grid')
            assert z.lag==m.lag!=0 and np.array_equal(z.bank,m.bank)
            assert not np.array_equal(z.y,m.y)
            native = passes(s,i,folder,'grid')
            quality,alt = np.fromfile(path,count=7)[5:7]
            row = (score(m,native,band,d,f) if len(set(native))>1 else
                   dict(base=native,why='unanimous-native',pick=-1))
            np.savez(file,digest=digest,quality=quality,alt=alt,**row)


def main():
    build()
    for case in CASES:
        generate(*case)
    for s,i,first in CASES:
        truth = reference(s,i)
        for seed in range(first,first+4):
            with np.load(OUT/f'{s}_{i}_{seed}.npz') as row:
                print(s,i,seed,round(float(row['quality']),4),int(row['alt']),end=' ')
                if str(row['why'])=='unanimous-native':
                    print('outside rule, errors',int(row['base'][0]^truth).bit_count())
                else:
                    audit(row,truth)


if __name__=='__main__':
    main()
