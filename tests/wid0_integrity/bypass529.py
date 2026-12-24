# SPDX-License-Identifier: GPL-3.0-or-later
"""Counterfactual recovery on pass disagreement. Record scores without
changing any stock decision. Use original observations to audit the scores."""
from trace529 import (root, Path, os, shutil, change, subprocess, run, targets,
                      TemporaryDirectory, json, np, unpack, sys, capture, source)
from map529 import read, scores, grid, word

dest = Path('bypass529')


def build():
    dest.mkdir(mode=0o700)
    for folder in ('m110d','channel'):
        shutil.copytree(source/folder,dest/folder)
    shutil.copyfile(source/'bench.cpp',dest/'bench.cpp')
    h = dest/'m110d/appd_walsh.h'
    s = h.read_text()
    key = '    if(profile526){'
    s = change(s,key,r'''
    if(expand524){
        auto file=std::string(std::getenv("BANK529"))+"."+
                  std::to_string((block-in.start_sym)/(channels*kWalshLen));
        auto fp=std::fopen(file.c_str(),"wbx");
        if(!fp)std::abort();
        auto put=[&](double x){if(std::fwrite(&x,sizeof x,1,fp)!=1)std::abort();};
        put(initial);put(score(initial));put(best.second);put(best.first);
        for(auto& p:ranked){put(p.second);put(p.first);}
        if(std::fclose(fp))std::abort();
        return original;
    }
''' + key)
    key = '        // Deep fades can leave a valid Short block boundary'
    s = change(s,key,r'''
        if(!weak_block && ip->input_bits==40 && v!=refined &&
           !(bq<.32 && alt_wins) && in.path_delay()){
            ref1=s1;ref2=s2;
            std::vector<double> raw(nbits),one,two;
            for(int j=0;j<nbits;j++)raw[j]=blk[(j*ip->increment)%nbits];
            if(!depuncture(raw,40,*wp,one,two))std::abort();
            expand524=true;
            auto unchanged=walsh_recover(in,pos-nsym*kWalshLen,recovery_timing,
                                         in.path_delay(),one,two,code,refined,ip->increment);
            expand524=false;
            if(unchanged!=refined)std::abort();
        }
''' + key)
    h.write_text(s)
    subprocess.run(['g++','-std=c++17','-O2','-static','-ffp-contract=off','-pthread',
                    f'-I{dest}', '-DM110D_WALSH_FING_THR=2.0',dest/'bench.cpp',
                    '-o',dest/'probe'],check=True)


def bank(seed):
    path = root/str(seed)
    t,order,noise,sha,rows = json.loads((path/'receiver').read_text())
    os.environ.update(PAYLOAD524=str(seed),NOISE526=str(noise),SHIFT524='0',
                      BANK529=str(dest/str(seed)))
    os.environ.pop('TRACE529',None)
    with TemporaryDirectory() as tmp:
        digest,(_,_,[a]),_ = run(t,order,Path(tmp)/'audio',exe=dest/'probe')
    assert digest==sha and a[:5]==rows[0][:5] and a[-1]==rows[0][-1]
    (dest/f'{seed}.ok').write_text(digest)


def decode(w):
    return np.roll((int(w)>>np.arange(40))&1,6)


def audit(seed):
    if not (dest/f'{seed}.ok').exists():
        bank(seed)
    digest,rows,traces = read(seed)
    assert (dest/f'{seed}.ok').read_text()==digest
    for i in range(rows[0][4]):
        path = dest/f'{seed}.{i}'
        if not path.exists():
            continue
        pairs = np.fromfile(path).reshape(-1,2)
        old, top = map(int,pairs[:2,0])
        z = grid(seed,'stock',i)
        assert old==word(traces['stock'][1,40*i:40*i+40])
        before,after = [scores(z,decode(w)) for w in (old,top)]
        np.testing.assert_allclose([before[0],after[0]],pairs[:2,1],rtol=0,atol=1e-10)
        print(seed,i,'delay',z.lag,'fit held gains',np.round(1000*(after-before),4))
        ref = unpack((root/str(seed)/'reference').read_text())[40*i:40*i+40]
        if len(ref)!=40:
            continue
        w = word(ref)
        fit = scores(z,ref)
        union = dict(zip(pairs[2:,0].astype(int),pairs[2:,1]))
        if w in union:
            np.testing.assert_allclose(fit[0],union[w],atol=1e-10,rtol=0)
        print('errors old, winner', (w^old).bit_count(),(w^top).bit_count(),
              'in union',w in union,'rank vs union',1+sum(v>fit[0]+1e-10 for v in union.values()),
              'ref minus top',np.round(1000*(fit-after),4),flush=True)


if __name__=='__main__':
    if not (dest/'probe').exists():
        build()
    for seed in (5290101,5290102,5290103,5290602,5290603):
        audit(seed)
