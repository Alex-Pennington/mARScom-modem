# SPDX-License-Identifier: GPL-3.0-or-later
"""Local synthetic diagnostic after predictive_panel.build() in private scratch.
Modes 0, 1 and 2 are native, real draw first and imaginary draw first.
Replay mode reads the same private audio file under a different generator setting.
"""
from pathlib import Path
from hashlib import sha256
import shutil
import subprocess
from tempfile import TemporaryDirectory
from pool_worker import design, score

root = Path('order523')
target = design('aarch64')[6902]
assert target == [4806902,-3,75,20,2,0,450,2550,'dual','10']


def change(s,old,new):
    assert s.count(old)==1,old
    return s.replace(old,new)


def build():
    root.mkdir(mode=0o700)
    for d in ('m110d','channel'):
        shutil.copytree(Path('predictive')/d,root/d)
    ch = root/'channel/appe_channel.h'
    s = change(ch.read_text(),'cd cnormal() { return cd(normal(), normal()) * std::sqrt(0.5); }',r'''
    cd cnormal() {
        if (!draw_order) return cd(normal(), normal()) * std::sqrt(0.5);
        double first_draw = normal();
        double second_draw = normal();
        return (draw_order==1 ? cd(first_draw,second_draw) : cd(second_draw,first_draw))*std::sqrt(0.5);
    }''')
    ch.write_text(s)
    h = root/'m110d/appd_walsh.h'
    s = change(h.read_text(),'auto predict=[&](uint64_t word){',
               'auto predict=[&](uint64_t word,int offset){')
    s = change(s,'const auto& y=received[timing_radius];',
               'const auto& y=received[timing_radius+offset];')
    s = change(s,'return 1-err/(energy[timing_radius]+1e-12);',
               'return 1-err/(energy[timing_radius+offset]+1e-12);')
    s = change(s,'double cv=predict(best.second)-predict(initial);',r'''
            double cv=predict(best.second,0)-predict(initial,0);
            std::fprintf(stderr,"edit %ld %d %.12g %d",block,delay,best.first-score(initial),
                         __builtin_popcountll(initial^best.second));
            for(int delta=-1;delta<=1;++delta){
                double proposal=predict(best.second,delta);
                double base=predict(initial,delta);
                std::fprintf(stderr," %.12g",proposal-base);
            }
            std::fprintf(stderr,"\n");''')
    h.write_text(s)
    src = 'inline int draw_order;\n'+Path('predictive/bench.cpp').read_text()
    src = change(src,'if (argc!=12) return 2;', '''if (argc!=15) return 2;
    draw_order=std::stoi(argv[12]);''')
    src = change(src,'for(const char* arm=argv[11];',r'''
    bool replay=std::string(argv[13])=="read";
    auto f=std::fopen(argv[14],replay?"rb":"wb");
    if(!f)return 3;
    size_t n=replay?std::fread(audio.data(),sizeof(double),audio.size(),f)
                   :std::fwrite(audio.data(),sizeof(double),audio.size(),f);
    if(n!=audio.size() || (replay && std::fgetc(f)!=EOF) || std::fclose(f))return 4;
    for(const char* arm=argv[11];''')
    (root/'bench.cpp').write_text(src)
    subprocess.run(['g++','-std=c++17','-O2','-pthread','-static','-s','-ffp-contract=off',
                    '-Wl,--build-id=none','-Iorder523','-DM110D_WALSH_FING_THR=2.0',
                    'order523/bench.cpp','-o','order523/probe'],check=True)


def run(t,order,path,replay=False,exe=root/'probe'):
    args=[exe,t[0],'short',*t[1:],order,'read' if replay else 'write',path]
    proc=subprocess.run(list(map(str,args)),capture_output=True,check=True,text=True,timeout=180)
    truth,*lines=proc.stdout.splitlines()
    assert ''.join(line[0] for line in lines)==t[-1]
    arms=[]
    for line in sorted(lines):
        *values,data=line.split(' ')
        arms.append([*map(int,values[1:9]),data])
    fingerprint=sha256(path.read_bytes()).hexdigest()
    return fingerprint,[t,truth,arms],proc.stderr.splitlines()


def show(result):
    digest,row,events=result
    t,truth,arms=row
    errors=[]
    for a in arms:
        errors.append((int(a[-1],16)^int(truth,16)).bit_count()
                      if len(a[-1])==len(truth) else None)
    return digest[:16],score(row),[a[:-1] for a in arms],errors,events


def compare(t):
    with TemporaryDirectory(dir=root) as folder:
        paths=[Path(folder)/str(i) for i in range(3)]
        values=[run(t,i,p) for i,p in enumerate(paths)]
        for i,v in enumerate(values):
            print(t[0],i,*show(v),flush=True)
        assert values[0]==values[1] or values[0]==values[2]
        if t[8]=='dual':
            assert values[1][0]!=values[2][0]
            for i in (1,2):
                assert run(t,3-i,paths[i],True)==values[i]
        return values


if __name__=='__main__':
    if not root.exists():
        build()
    compare(target)
