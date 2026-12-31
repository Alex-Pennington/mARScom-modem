# SPDX-License-Identifier: GPL-3.0-or-later
"""WID 0 buffered SHORT transient pilot, no production changes."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys

from final605 import build as compile_pair, checked, collect, label, trial
from order523 import change


def cases():
    for i in range(12):
        modes = ('pulse','dual') if i<8 else ('clean' if i<10 else 'null',)
        for j,mode in enumerate(modes):
            yield [26123900+i, mode, '01' if (i+j)%2==0 else '10']


def channel(s):
    return change(s, '    run_biquads(audio_filter(c, fs), y);', '''
    if(pulse610) {
        double energy=0;
        for(double sample:y) energy+=sample*sample;
        const double amp=32*std::sqrt(energy/y.size());
        const int start=int(y.size())-fs/5-3*40*32*4+1664;
        if(fs!=9600 || start<0 || start+7*97>=int(y.size())) std::abort();
        for(int i=0;i<8;++i) y[start+i*97]+=i%2 ? -amp : amp;
    }
    run_biquads(audio_filter(c, fs), y);''')


BLANK = '''
int blank610(const std::vector<double>& input,std::vector<double>& output) {
    std::vector<double> magnitude;
    magnitude.reserve(input.size());
    for(double x:input) magnitude.push_back(std::abs(x));
    if(magnitude.empty()) return 0;
    auto middle=magnitude.begin()+magnitude.size()/2;
    std::nth_element(magnitude.begin(),middle,magnitude.end());
    double median=*middle;
    if(magnitude.size()%2==0) median=(median+*std::max_element(magnitude.begin(),middle))/2;
    if(median<=0) return 0;
    int changed=0;
    for(int i=0;i<int(input.size());++i) {
        if(std::abs(input[i])<=12*median) continue;
        for(int j=std::max(0,i-4);j<=std::min(int(input.size())-1,i+20);++j) {
            if(output[j]!=0) ++changed;
            output[j]=0;
        }
    }
    return changed;
}
'''


def fixture(s):
    s = change(s, 'inline int draw_order;', 'inline int draw_order; inline bool pulse610;')
    s = change(s, 'int main(int argc, char **argv) {', BLANK+'\nint main(int argc, char **argv) {')
    s = change(s, 'int size=small ? 12+int(rng.uniform()*49) : 120;',
               'int size=15-(seed&1);')
    s = change(s, 'auto audio=appe::apply(burst(payload,0),kSampleRate,cfg,stats);',
               '''pulse610=mode=="pulse";
    auto tx=burst(payload,0);
    auto audio=mode=="clean" ? tx : appe::apply(tx,kSampleRate,cfg,stats);''')
    s = change(s, "use_predict=*arm=='1';", '''use_predict=false;
        const auto original=audio;
        auto input=audio;''')
    s = change(s, 'auto r=AppDRx(RxOptions{}).run(audio,kSampleRate);',
               '''int changed=*arm=='1' ? blank610(original,input) : 0;
        auto r=AppDRx(RxOptions{}).run(input,kSampleRate);''')
    return change(s, '        rusage u{};', r'''
        if(audio!=original) return 5;
        std::fprintf(stderr,"%c %d\n",*arm,changed);
        rusage u{};''')


def build(src, dest):
    compile_pair(src,dest,(fixture,channel,lambda s:s))


def evaluate(row):
    (seed, mode, _), _, truth, (a,b) = row
    x,old,flags = a
    y,new,(changed,) = b
    checked(len(bytes.fromhex(truth))==15-seed%2 and len(x)==len(y)==13, 'fields')
    checked(flags==[0] and changed>=0 and min(x[8],y[8])>0, 'counters')
    checked(changed or (x[:8]==y[:8] and old==new), 'unexplained difference')
    pair = label(mode,truth,a)+label(mode,truth,b)
    return pair, Counter(
        samples=changed, activated=int(changed>0),
        stock_acq=x[0], trial_acq=y[0], stock_eom=x[2], trial_eom=y[2],
        marker=int(x[2] and x[2:4]!=y[2:4]),
        fragment=int(not x[2] and old!=new),
        wrong_change=int(pair=='WW' and old!=new),
        stock_ns=x[8],trial_ns=y[8])


def decision(p,c):
    checked([sum(p[k].values()) for k in ('pulse','dual','clean','null')]==[8,8,2,2],
            'incomplete design')
    if c['dual']['activated'] or c['clean']['activated']:
        return 'reject control activation'
    if p['clean']['EE']!=2 or p['null']['MM']!=2:
        return 'reject clean or noise failure'
    if any(c['all'][k] for k in ('marker','fragment','wrong_change')):
        return 'reject release change'
    if any(p['all'][t] for t in ('EW','EM','MW')):
        return 'reject integrity failure'
    if not p['pulse']['WE']:
        return 'stop no exact repair'
    return 'preliminary pass'


def report(dest):
    p,c = defaultdict(Counter),defaultdict(Counter)
    hashes,messages = set(),{}
    for i,case in enumerate(cases()):
        row=json.loads((dest/f'{i:02d}.json').read_text())
        args,digest,truth,arms=row
        seed,mode,_=case
        checked(args==case and len(bytes.fromhex(digest))==32 and digest not in hashes,
                'case or waveform')
        checked(messages.setdefault(seed,truth)==truth,'unpaired payload')
        hashes.add(digest)
        pair,cost=evaluate(row)
        if cost['activated'] or 'W' in pair:
            print('event',seed,mode,pair,cost['samples'],[a[0][2:4] for a in arms])
        for k in [mode,'all']+(['signal'] if mode!='null' else []):
            p[k][pair]+=1
            c[k].update(cost)
    checked(len(hashes)==20 and len(messages)==12,'coverage')
    for k in p:
        print(k,dict(p[k]),dict(c[k]))
    print(decision(p,c))
    return p,c


if __name__ == '__main__':
    if len(sys.argv)!=3:
        raise SystemExit('pulse610.py order523 new-private-output')
    src,out=map(Path,sys.argv[1:])
    build(src,out)
    trial(out/'probe',out/'results',cases,collect)
    report(out/'results')
