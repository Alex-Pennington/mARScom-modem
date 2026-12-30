# SPDX-License-Identifier: GPL-3.0-or-later
"""Test union-trained alternatives after a veto, in a scratch receiver only."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from neighbor603n import image, MANIFEST, reduced, score, change, run

ANCHORS = (4907378,4900245,4907717,4903381,4806902,4802289,4909383)
CONTROL = (4805531,4805705,4804540,4804665,4906068,4906088,4905275,4905371)


def patch(s):
    start = s.index('        std::vector<int> interleaved(nbits);')
    end = s.index('        auto refined =',start)
    body = change(s[start:end],'s1, s2)) return;', 's1, s2)) std::abort();')
    body = change(body,'if (!used[i][o]) continue;', 'if (!mask603[o]) continue;')
    helper = '''
        auto train603 = [&](const std::vector<int>& v){
            std::array<bool,NF> mask603{};
            for(const auto& row:used)
                for(int o=0;o<NF;++o) mask603[o]=mask603[o] || row[o];
            std::vector<double> coded(nbits),s1,s2;
''' + body + '''
            return walsh_closed_path(s1,s2,code);
        };
'''
    s = s[:end]+helper+s[end:]
    k = 'inline std::vector<int> walsh_recover('
    s = change(s,k,'template<class Trainer>\n'+k)
    s = change(s,'const std::vector<int>& original, int increment) {',
               'const std::vector<int>& original, int increment, Trainer train603) {')
    s = change(s,'s1, s2, code, refined, ip->increment);',
               's1, s2, code, refined, ip->increment, train603);')
    return change(s,'if(cv<=0){blocked++;return original;}',r'''
            if(cv<=0){
                ++blocked;
                if(trial603){
                    std::vector<int> label(channels);
                    for(int i=0;i<channels;++i) label[i]=(best.second>>i)&1;
                    auto alt=train603(label);
                    auto word=pack(alt);
                    double fit=score(word)-best.first;
                    double margin=predict(word,0)-predict(initial,0);
                    bool take=fit>0 && margin>0;
                    std::fprintf(stderr,"Union603 %ld %.12g %.12g %d %d %d\n",block,
                        fit,margin,int(take),int(word==initial),int(word==best.second));
                    if(take)return alt;
                }
                return original;
            }''')


def build(d,transform=patch):
    shutil.copytree('order523',d,ignore=shutil.ignore_patterns('probe'))
    f = d/'m110d/appd_walsh.h'
    f.write_text(transform(f.read_text()))
    f = d/'bench.cpp'
    f.write_text('inline bool trial603;\n'+change(f.read_text(),"use_predict=*arm=='1';",
                 "use_predict=*arm!='0'; trial603=*arm=='2';"))
    subprocess.run(['g++','-std=c++17','-O2','-pthread','-static','-s','-ffp-contract=off',
                    '-Wl,--build-id=none','-I'+str(d),'-DM110D_WALSH_FING_THR=2.0',
                    d/'bench.cpp','-o',d/'probe'],check=True)


def cases(root):
    files = image(root,MANIFEST)
    selected = {}
    controls = []
    for order,arch in enumerate(('arm64','x86_64'),1):
        rows = [r for i in range(648) for r in
                json.loads(files[f'39-{arch}/results/batch-{i:04d}.json'])[2]
                if order==1 or r[0][0]>=4900016]
        for tag in ('WEE','WWW'):
            matching = [r[0][0] for r in rows for a,p in [r[2]] if score(r)==tag
                        and p[6:8]==[1,1] and a[-1]!=p[-1] and a[3]==p[3]==4*len(r[1])]
            mid = len(matching)//2
            controls.extend(matching[mid:mid+2])
        for r in rows:
            seed = r[0][0]
            if seed in ANCHORS+CONTROL:
                assert seed not in selected
                selected[seed] = (order,reduced(r))
    assert tuple(controls)==CONTROL and len(selected)==15
    for seed in ANCHORS+CONTROL:
        yield selected[seed]


def check(root,d,transform=patch):
    build(d,transform)
    for order,(t,truth,pair) in cases(root):
        with TemporaryDirectory() as tmp:
            _,(_,ref,arms),log = run(t[:-1]+[t[-1]+'2'],order,Path(tmp)/'wave',exe=d/'probe')
        assert truth==ref and arms[:2]==pair
        a,p,c = arms
        assert a[:5]==p[:5]==c[:5] and c[:4]==[1,1,1,len(truth)*4]
        assert all(len(x[-1])==len(truth) for x in arms)
        delta = [l.split()[1:] for l in log if l.startswith('Union603 ')]
        assert len(delta)==c[7]
        err = [(int(x[-1],16)^int(truth,16)).bit_count() for x in arms]
        print(t[0],err,'same-veto',c[-1]==p[-1],delta,flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    check(*map(Path,sys.argv[1:]))
