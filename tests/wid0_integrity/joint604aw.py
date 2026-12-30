# SPDX-License-Identifier: GPL-3.0-or-later
"""Integrated scratch-only joint fit and three-offset dominance check."""
import subprocess
from itertools import count,islice
from select603ac import patch,build,change,image,MANIFEST,json
from fresh603ag import Path,sys,TemporaryDirectory,fixture,grade
from pool_worker import design

SELECTED = (4803156,4904881,4802302,4905275,4802051,4906577,4806902)


def joint(s):
    s = change(patch(s),'Trainer train603) {',
               'Trainer train603, const std::vector<int>& first604) {')
    s = change(s,'ip->increment, train603);','ip->increment, train603, v);')
    # Replace the old prediction veto entirely. Run only arms 0 and 2.
    begin = s.index('    if(best.second!=initial){')
    end = s.index('    std::vector<int> result(channels);',begin)
    return s[:begin]+r'''
    if(trial603){
        const auto stock=best.second;
        const auto u=pack(train603(first604)),v=pack(train603(original));
        for(auto word:{u,v}){
            if(word==stock)continue;
            bool wins=true;
            double fit=score(word);
            for(auto rival:{stock,u,v}){
                if(word==rival)continue;
                if(!(fit>score(rival))){ wins=false; break; }
                for(int offset=-1;offset<=1;offset++){
                    double proposal=predict(word,offset);
                    if(!(proposal>predict(rival,offset))){ wins=false; break; }
                }
                if(!wins)break;
            }
            if(wins){
                best={fit,word};
                std::fprintf(stderr,"Switch604 %ld\n",block);
                break;
            }
        }
    }
    if(best.second!=initial)++changes;
'''+s[end:]


def selected(root):
    files = image(root,MANIFEST)
    found = {}
    for order,arch in enumerate(('arm64','x86_64'),1):
        for i in range(648):
            for t,truth,pair in json.loads(files[f'39-{arch}/results/batch-{i:04d}.json'])[2]:
                if t[0] in SELECTED:
                    assert t[0] not in found
                    found[t[0]] = (order,t,truth,pair[0][:8]+pair[0][-1:])
    for seed in SELECTED:
        yield found[seed]


def fresh():
    eligible = (s for s in count(30128300) if len(fixture(s))>=70 and len(fixture(s))%10==0)
    for i,seed in enumerate(islice(eligible,12)):
        source = SELECTED[i%4]
        order = 1+i%2
        t = list(design('aarch64' if order==1 else 'x86_64')[source%100000])
        assert t[0]==source and t[-2]=='dual'
        t[0] = seed
        if 8<=i<10:
            t[1] = 8
        if i>=10:
            t[-2] = 'null'
        yield order,t,fixture(seed),None


def screen(exe,folder,cases):
    cpu = [0,0]
    peak = gains = 0
    for i,(order,t,truth,ref) in enumerate(cases):
        seed = t[0]
        arms = '02' if i%2==0 else '20'
        args = [exe,seed,'short',*t[1:-1],arms,order,'write',folder/'wave']
        p = subprocess.run(list(map(str,args)),capture_output=True,text=True,check=True,timeout=180)
        check,*lines = p.stdout.splitlines()
        assert check==truth==fixture(seed) and ''.join(l[0] for l in lines)==arms
        rows = []
        for k,line in enumerate(sorted(lines)):
            *values,data = line.split(' ')
            row = [*map(int,values[1:]),data]
            assert len(row)==14
            cpu[k]+=row[8]
            peak = max(peak,row[12])
            rows.append(row)
        old,new = rows
        kind = 'selected' if ref is not None else 'weak' if i<8 else 'strong' if i<10 else 'null'
        result,ok = grade(kind,truth,old,new)
        if ref is not None:
            assert old[:8]+old[-1:]==ref
            ok &= result==('WE' if i<2 else 'WW' if i<4 else 'EE')
        gains += result=='WE'
        print(seed,kind,result,'ends',old[3],new[3],'calls',old[5],new[5],
              'switches',p.stderr.count('Switch604 '),'same',old[-1]==new[-1],flush=True)
        if not ok:
            print('reject',seed)
            return False
    print('gains',gains,'CPU s',[x/1e9 for x in cpu],'peak KiB',peak,flush=True)
    return gains>0


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    root,d = map(Path,sys.argv[1:])
    build(d,joint)
    with TemporaryDirectory() as folder:
        if screen(d/'probe',Path(folder),selected(root)):
            if screen(d/'probe',Path(folder),fresh()):
                print('screen passed')
            else:
                print('no qualification')
