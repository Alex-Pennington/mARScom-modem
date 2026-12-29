"""Isolate busy end advancement with unclean and complete middle transmissions."""
from pathlib import Path
import subprocess
import sys
import tempfile
from collections import defaultdict
from io import BytesIO
import tarfile

import trio775


def once(text, anchor, new):
    if text.count(anchor)!=1:
        raise ValueError(anchor)
    return text.replace(anchor,new)


def driver():
    s = trio775.SOURCE
    s = once(s,'if (argc!=2)','if (argc!=3)')
    s = once(s,'std::vector<uint8_t> truth;', '''std::vector<uint8_t> truth,second;
    const bool full=std::atoi(argv[2])!=0;''')
    s = once(s,'data(i==2?64:640)','data(i==2 || (i==1 && full)?64:640)')
    s = once(s,'if (i==2) truth=data;', '''if (i==2) truth=data;
        if (i==1) second=data;''')
    s = once(s,'if (i!=2) x.resize','if (i==0 || (i==1 && !full)) x.resize')
    s = once(s,'        std::vector<float> pcm', '''        if (full && std::string(t.name)!="slot" && std::string(t.name)!="strong") continue;
        if (!full && std::string(t.name)!="slot" && std::string(t.name)!="weak") continue;
        std::vector<float> pcm''')
    s = once(s,'check(!r.clean && !r.eom_seen && r.detect_metric>=0.82);','''check(r.detect_metric>=0.82);
                    if (full) check(r.clean && r.eom_seen && r.bits.size()==512 && r.bytes==second);
                    else check(!r.clean && !r.eom_seen);''')
    s = once(s,'wrong+=r.clean && !hit;', '''wrong+=r.clean && !hit &&
                    !(full && std::abs(r.start_sample-7024)<=8 && r.bytes==second);''')
    s = once(s,'std::printf("%d %s', '''for(auto& b:rows) {
                auto report=burst_json(b,0,"");
                std::fprintf(stderr,"%s ",report.c_str());
                for (auto bit:b.bits) std::fprintf(stderr,"%d",int(bit));
                std::fprintf(stderr,"\\n");
            }
            std::printf("%d %s''')
    return s


def build(repo,root):
    archive = subprocess.check_output(['git','-C',repo,'archive',trio775.PIN,'third_party/m110b-appc'])
    with tarfile.open(fileobj=BytesIO(archive)) as f:
        f.extractall(root,filter='data')
    src = root/'third_party/m110b-appc'
    (src/'trio.cpp').write_text(driver())
    opts = ['g++','-O2','-std=c++17','-ffp-contract=off','-pthread','-Isrc','-I.']
    common = 'appc_tx dsp fec turbo chanest paramchan tables wav channel'.split()
    subprocess.run(opts+['-c','trio.cpp']+['src/'+u+'.cpp' for u in common],cwd=src,check=True)
    text = (src/'src/appc_rx.cpp').read_text()
    line = 'busy_until = inside_busy ? std::max(busy_until, end) : end;'
    (src/'src/hold.cpp').write_text(once(text,line,'if (!inside_busy || last_clean) '+line))
    for label,rx in [('native','appc_rx'),('hold','hold')]:
        subprocess.run(opts+['src/'+rx+'.cpp','trio.o']+[u+'.o' for u in common]+
                       ['-o',root/label],cwd=src,check=True)


def run(repo):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        build(repo,root)
        for seed in (7760101,7760102):
            for full in (0,1):
                events = defaultdict(dict)
                for label in ('native','hold'):
                    p = subprocess.run([root/label,str(seed),str(full)],capture_output=True,
                                       check=True,timeout=240)
                    reports = iter(p.stderr.splitlines())
                    for line in p.stdout.decode().splitlines():
                        s,k,a,n,*rest=line.split()
                        assert int(s)==seed
                        key=(k,int(a))
                        assert key not in events[label]
                        events[label][key]=[next(reports) for _ in range(int(n))]
                        print(label,full,line,flush=True)
                    assert not list(reports)
                assert events['native'].keys()==events['hold'].keys()
                for key,base in events['native'].items():
                    trial=events['hold'][key]
                    assert trial[:len(base)]==base
                    if key[0]=='weak' and key[1] and not full:
                        assert len(trial)==3 and trial[2]==events['native']['weak',0][1]
                    else:
                        assert len(base)==len(trial)


def check(log):
    pending = {(label,full,seed,case,arm)
               for label in ('native','hold') for full in (0,1)
               for seed in (7760101,7760102)
               for case in ('slot','strong' if full else 'weak')
               for arm in range(3)}
    for line in log.read_text().splitlines():
        label,f,s,k,a,n,hit,wrong,middle,first,end,join,metric = line.split()
        pending.remove((label,int(f),int(s),k,int(a)))
        extra = int(a)!=0
        loss = extra and (k=='slot' or (k=='weak' and label=='native'))
        assert int(hit)==int(not loss) and not int(wrong)
        assert int(middle)==int(extra) and int(n)==1+int(extra)+int(not loss)
        if extra:
            assert (int(end)>int(first))==(f=='0')
    assert not pending
    print('48 observations matched')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    if sys.argv[1]=='check':
        check(Path(sys.argv[2]))
    else:
        run(Path(sys.argv[1]).resolve())
