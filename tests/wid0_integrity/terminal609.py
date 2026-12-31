# SPDX-License-Identifier: GPL-3.0-or-later
"""Controlled LONG terminal check. Receiver trace stays in private scratch."""
from collections import Counter, defaultdict
from pathlib import Path
import json
import sys

import alternate609 as base
from final605 import checked, label, trial
from order523 import change


def selected():
    return list(base.cases())[12:16]


def fresh():
    for seed, mode, order in base.cases():
        if seed <= 26123701 or mode in ('high','null'):
            yield [seed+100,mode,order]


def fixture(src):
    s = change(base.fixture(src), 'inline bool use_predict, arm609;',
               '#include <vector>\ninline std::vector<int> stages609;\ninline bool use_predict, arm609;')
    s = change(s, 'arm609=*arm', 'stages609.clear(); arm609=*arm')
    s = change(s, r'"%c %d %d %d %d %d\n"', r'"%c %d %d %d %d %d"')
    return change(s, '        rusage u{};', r'''
        for(int bit: stages609) std::fprintf(stderr," %d",bit);
        std::fprintf(stderr,"\n");
        rusage u{};''')


TRACE = '''
    auto trace609=[](const std::vector<int>& word) {
        for(int i=0;i<576;++i) stages609.push_back(word[(i+570)%576]);
    };
'''


def receiver(src):
    s = change(base.receiver(src), base.SAVE, base.SAVE.replace(
        'outbits.empty() && pending.empty() && v!=refined',
        'outbits.size()==576 && pending.empty()').replace(
        'observations609=std::move(corr);', '''trace609(v);
                trace609(refined);
                trace609(walsh_closed_path(s1,s2,code));
                observations609=std::move(corr);'''))
    s = change(s, '    std::vector<int> training609;', TRACE+'    std::vector<int> training609;')
    s = change(s, 'r.eom_bit>576 && r.eom_bit%8==0',
               'r.eom_bit>576 && r.eom_bit+32<=1152 && r.eom_bit%8==0')
    s = change(s, 'const auto proposal=viterbi_tb(s1,s2,code);',
               'const auto proposal=walsh_closed_path(s1,s2,code); trace609(proposal);')
    s = change(s, 'if(test[i]!=training609', 'if(test[576+i]!=training609')
    s = change(s, 'test[i]=proposal', 'test[576+i]=proposal')
    return change(s, 'if(walsh_find_eom(test,verify) && verify.eom_bit==r.eom_bit)',
                  '''if(std::equal(test.begin()+r.eom_bit,test.end(),outbits.begin()+r.eom_bit)
                       && walsh_find_eom(test,verify) && verify.eom_bit==r.eom_bit)''')


def build(src, dest):
    base.compile_pair(src, dest, (fixture, lambda s: s, receiver))


def bits(data):
    return [int(b) for byte in bytes.fromhex(data) for b in f'{byte:08b}']


def evaluate(row):
    (_, mode, _), _, truth, (a,b) = row
    x, old, flags = a
    y, new, trace = b
    eligible, proposed, left, right, edit = trace[:5]
    checked(len(bits(truth))==960 and len(x)==len(y)==13 and x[:8]==y[:8] and
            x[8]>0 and y[8]>0, 'input or endpoint drift')
    checked(flags==[eligible,0,0,0,0] and 0<=proposed<=eligible<=1 and
            0<=edit<=min(left,right)<=max(left,right)<=proposed, 'votes')
    checked(edit==int(old!=new) and old[:144]==new[:144], 'unaccounted edit')
    data = trace[5:]
    checked(len(data) in (0,1728,2304) and all(t in (0,1) for t in data), 'trace')
    checked((len(data)==2304)==bool(eligible), 'exposure')
    errors = []
    if eligible:
        checked(x[:3]==[1,1,1] and 576<x[3]<=1120 and x[3]%8==0 and x[4]==2,
                'marker')
        stages = [data[i:i+576] for i in range(0,len(data),576)]
        _, stock, _, alternative = stages
        n = x[3]-576
        checked(bits(old)[576:]==stock[:n] and proposed==int(stock!=alternative),
                'stock or proposal')
        checked(bits(new)[576:]==(alternative if edit else stock)[:n], 'output')
        marker = bits('4b65a5b2')
        checked(stock[n:n+32]==marker, 'stock marker')
        test = bits(old)[:576]+alternative
        same_end = (stock[n:]==alternative[n:] and
                    not any(test[i:i+32]==marker for i in range(x[3])))
        checked(edit==int(left and right and same_end), 'marker guard')
        errors = [sum(j!=k for j,k in zip(word,bits(truth)[576:])) for word in stages]
    pair = label(mode,truth,a)+label(mode,truth,b)
    return pair, errors, Counter(eligible=eligible, proposed=proposed, edits=edit,
                                exposed_exact=eligible*(pair=='EE'),
                                wrong_change=edit*(pair=='WW'), stock_ns=x[8], trial_ns=y[8])


def report(dest, previous=None):
    counts, pairs, seen, truths = defaultdict(Counter), defaultdict(Counter), set(), {}
    roster = selected if previous else fresh
    for i,case in enumerate(roster()):
        row = json.loads((dest/f'{i:02d}.json').read_text())
        args, digest, truth, (a,b) = row
        checked(case==args and digest not in seen and len(bytes.fromhex(digest))==32,
                'case or waveform')
        seen.add(digest)
        checked(truths.setdefault(case[0],truth)==truth, 'truth mismatch')
        if previous:
            ref = json.loads((previous/f'{12+i:02d}.json').read_text())
            arm = ref[3][0]
            checked(ref[:3]==row[:3] and arm[0][:8]==a[0][:8] and arm[1]==a[1],
                    'stock replay drift')
        pair, errors, c = evaluate(row)
        print(case[:2], pair, b[2][:5], errors)
        keys = [case[1], 'all']
        if case[1]!='null':
            keys.append('signal')
            if case[1]!='high':
                keys.append('stress')
        for key in keys:
            counts[key].update(c)
            pairs[key][pair] += 1
    print(dict(pairs['all']), dict(counts['all']))
    if previous:
        passed = pairs['all']==Counter(EE=3,WE=1) and counts['all']['eligible']==4
    else:
        passed = (pairs['null']==Counter(MM=2) and pairs['high']==Counter(EE=2)
                  and pairs['stress']['WE']>0 and counts['signal']['exposed_exact']>0
                  and not counts['all']['wrong_change']
                  and set(pairs['stress']) <= {'EE','WE','WW','MM'})
    print('advance' if passed else 'park')
    return passed


if __name__ == '__main__':
    if len(sys.argv)!=4:
        raise SystemExit('terminal609.py order523 alternate/results new-private-output')
    src,previous,out = map(Path,sys.argv[1:])
    build(src,out)
    trial(out/'probe',out/'selected',selected,base.decode)
    if report(out/'selected',previous):
        trial(out/'probe',out/'fresh',fresh,base.decode)
        report(out/'fresh')
