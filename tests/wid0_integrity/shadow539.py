# SPDX-License-Identifier: GPL-3.0-or-later
"""Measure list omission vs metric loss. Shadow results cannot enter the parser."""
import os
import shutil
from tempfile import TemporaryDirectory
from unittest.mock import patch
from freeze539 import OUT, TARGET, ROOT, np, json, freeze, passes, grid
from probe530 import dest, change, compile_probe
from trace529 import run
from audit525 import fit, matrix

WORK = OUT/'shadow'


def build():
    WORK.mkdir(mode=0o700,parents=True,exist_ok=True)
    if (WORK/'probe').exists():
        return
    for d in ('channel','m110d'):
        shutil.copytree(dest/d,WORK/d,dirs_exist_ok=True)
    shutil.copyfile(dest/'bench.cpp',WORK/'bench.cpp')
    header = WORK/'m110d/appd_walsh.h'
    key = '        if (!weak_block && bq < 0.32 && ip->input_bits == 40 && alt_wins) {'
    src = change(header.read_text(),key,r'''
        const bool actual539=!weak_block && bq<0.32 && ip->input_bits==40 && alt_wins;
        const auto idx539=std::to_string((pos-in.start_sym)/(nsym*kWalshLen)-1);
        const bool extra539=std::getenv(("SHADOW539_"+idx539).c_str());
        if (actual539 || extra539) {''')
    key = '        std::fprintf(stderr,"quality %d %.7f %d %d %d\\n",'
    src = change(src,key,r'''
        if(extra539){
            if(actual539 || !recovery_delay)std::abort();
            refined=middle529;
        }
''' + key)
    key = '        for(auto& pair:ranked){put(pair.second);put(pair.first);}'
    src = change(src,key,key+r'''
        if(!expand524){
            auto input=std::string(path)+".extra."+index530;
            if(auto in539=std::fopen(input.c_str(),"rb")){
                uint64_t w;
                while(std::fread(&w,sizeof(w),1,in539)==1){put(w);put(score(w));}
                if(std::fclose(in539))std::abort();
            }
        }''')
    header.write_text(src)
    compile_probe(WORK)


def capture(s,indices,extra):
    p = ROOT/str(s)
    t,order,seed,digest,[stock] = json.loads((p/'receiver').read_text())
    target = WORK/str(s)
    if target.exists():
        assert (target/'ready').read_text()==digest
        return target
    with TemporaryDirectory(dir=WORK) as tmp:
        out = WORK/(str(s)+'.pending')
        out.mkdir(exist_ok=True)
        prefix = os.path.join(tmp,'bank')
        for i,words in extra.items():
            np.array(words,dtype='uint64').tofile(f'{prefix}.extra.{i}')
        added = [i for i in indices if not (p/f'bank.native.{i}').exists()]
        env = {f'SHADOW539_{i}':'1' for i in added}
        with patch.dict(os.environ,**env,PAYLOAD524=str(s),NOISE526=str(seed),
                        SHIFT524='0',TRACE529=os.path.join(tmp,'g'),BANK530=prefix):
            sha,(_,_,[logged]),_ = run(t,order,p/'audio',True,WORK/'probe')
        assert sha==digest and logged[:5]==stock[:5] and logged[7:]==stock[7:]
        assert logged[5]==2*(stock[5]+len(added))
        shadow_changes = 0
        for i in indices:
            assert (p/f'stock.{i}').read_bytes()==open(f'{tmp}/g.{i}','rb').read()
            for kind in ('native','wide'):
                name = f'bank.{kind}.{i}'
                data = np.fromfile(f'{tmp}/{name}').reshape(-1,2)
                if kind=='native':
                    assert len(data)==1539+len(extra.get(i,[]))
                    if i in added:
                        shadow_changes += int(data[0,0]!=data[1,0])
                if i not in added:
                    old = np.fromfile(p/name).reshape(-1,2)
                    np.testing.assert_array_equal(old,data[:len(old)])
                data.tofile(out/name)
        assert logged[6]==stock[6]+shadow_changes
        (out/'ready').write_text(sha)
        out.replace(target)
    return target


def audit():
    chosen = freeze()
    build()
    with np.load(OUT/'choices.npz') as data:
        extras = {i:data[f'words{i}'] for i in chosen}
    folder = capture(TARGET,chosen,extras)
    for i,w in chosen.items():
        native = np.fromfile(folder/f'bank.native.{i}').reshape(-1,2)
        wide = np.fromfile(folder/f'bank.wide.{i}').reshape(-1,2)
        words,values = native[1539:].T
        np.testing.assert_array_equal(words,extras[i])
        z = grid(TARGET,i,ROOT,'stock')
        for k in [0,1,2,10,1539+values.argmax(),1539+np.flatnonzero(words==w).item()]:
            a,b = native[k]
            np.testing.assert_allclose(fit(z,matrix(z,int(a))).max(),b,rtol=0,atol=1e-10)
        win = values[words==w].item()
        print('block',i,'projected rank',1+int((values>win+1e-10).sum()),
              'metric lead over native winner per thousand',round(1000*(win-native[1,1]),4),
              'projected best distance',int(w^int(words[values.argmax()])).bit_count(),flush=True)
        for name,rows in [('first',native[:1539]),('expanded',wide)]:
            dist = [int(int(a)^w).bit_count() for a in rows[:,0]]
            print(name,'listed',len(rows)-2,'nearest',min(dist[2:]),
                  'top eight nearest',min(dist[2:10]),'winner distance',dist[1],
                  'winner equals refinement',rows[0,0]==rows[1,0],flush=True)


if __name__=='__main__':
    audit()
