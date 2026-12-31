# SPDX-License-Identifier: GPL-3.0-or-later
"""WID 0 buffered LONG retraining. See alternate609-plan.md."""
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

from final605 import build as compile_pair, checked, label, trial
from order523 import change


def cases():
    for i in range(9):
        modes = ('--', '-+', '+-', '++') if i < 5 else ('high' if i < 7 else 'null',)
        for j, mode in enumerate(modes):
            yield [26123700+i, mode, '01' if (i+j)%2 == 0 else '10']


def fixture(s):
    s = change(s, 'inline bool use_predict;', '''
inline bool use_predict, arm609;
inline int eligible609, proposed609, left609, right609, changed609;''')
    s = change(s, "use_predict=*arm=='1';", """use_predict=false;
        arm609=*arm=='1';
        eligible609=proposed609=left609=right609=changed609=0;
        const auto frozen609=audio;""")
    return change(s, '        rusage u{};', r'''
        if(audio!=frozen609) return 5;
        std::fprintf(stderr,"%c %d %d %d %d %d\n",*arm,eligible609,proposed609,
                     left609,right609,changed609);
        rusage u{};''')


SAVE = '''
        if (ip->input_bits==576 && w.interleaver==3 && !weak_block &&
            outbits.empty() && pending.empty() && v!=refined) {
            training609=refined;
            if(arm609) {
                observations609=std::move(corr);
                mask609=std::move(used);
            }
        }
'''

RETRY = '''
    if (!training609.empty() && r.eom && r.eom_bit>576 && r.eom_bit%8==0) {
        ++eligible609;
        if (arm609) {
            const auto& corr=observations609;
            const auto& used=mask609;
            auto encode609=[&](const std::vector<int>& v) {
ENCODE609
                return interleaved;
            };
            const auto interleaved=encode609(training609);
            std::vector<double> coded(nbits),s1,s2;
RESCORE609
            const auto proposal=viterbi_tb(s1,s2,code);
            if(proposal!=training609) {
                ++proposed609;
                const auto second=encode609(proposal);
                auto symbol=[](const std::vector<int>& bits,int j) {
                    return 2*bits[2*j]+bits[2*j+1];
                };
                double support[2]{};
                for(int i=0;i<nsym;++i) {
                    int a=symbol(interleaved,i), b=symbol(second,i);
                    if(a==b) continue;
                    for(int side=0;side<2;++side) {
                        for(int o=0;o<NF;++o) {
                            if(!used[i][o]) continue;
                            cplx g{};
                            double weight=0;
                            for(int h=1;h<=8;h++) {
                                int j=i+(side?h:-h);
                                if(j<0 || j>=nsym) break;
                                int d=symbol(interleaved,j);
                                if(d!=symbol(second,j)) continue;
                                g+=(9.0-h)*corr[j][4*o+d];
                                weight+=9-h;
                            }
                            if(weight>0)
                                support[side]+=std::real((corr[i][4*o+b]-corr[i][4*o+a])
                                                        *std::conj(g))/weight;
                        }
                    }
                }
                left609=support[0]>0;
                right609=support[1]>0;
                if(left609 && right609) {
                    auto test=outbits;
                    for(int i=0;i<576;++i) {
                        if(test[i]!=training609[(i+570)%576]) std::abort();
                        test[i]=proposal[(i+570)%576];
                    }
                    RxResult verify{};
                    if(walsh_find_eom(test,verify) && verify.eom_bit==r.eom_bit) {
                        outbits.swap(test);
                        ++changed609;
                    }
                }
            }
        }
    }
'''


def receiver(s):
    # Reuse the native encoder and estimator verbatim for the extra pass.
    a = s.index('        std::vector<int> interleaved(nbits);', s.index('inline void decode_walsh('))
    b = s.index('        std::vector<double> rescored(nbits);', a)
    c = s.index('        auto refined = ip->input_bits', b)
    score = change(s[b:c], 'if (!depuncture(coded, ip->input_bits, *wp, s1, s2)) return;',
                   'if (!depuncture(coded, ip->input_bits, *wp, s1, s2)) std::abort();')
    retry = RETRY.replace('ENCODE609', s[a:b]).replace('RESCORE609', score)
    s = change(s, '    std::vector<double> srt;', '''    std::vector<double> srt;
    std::vector<int> training609;
    std::vector<std::array<cplx,NF*4>> observations609;
    std::vector<std::array<bool,NF>> mask609;''')
    s = change(s, '        v = std::move(refined);', SAVE+'        v = std::move(refined);')
    return change(s, '    long nb = r.eom ?', retry+'    long nb = r.eom ?')


def build(src, dest):
    compile_pair(src, dest, (fixture, lambda s: s, receiver))


def settings(case):
    seed, mode, _ = case
    corner = ('--' if seed%2 else '++') if mode in ('null', 'high') else mode
    return (8 if mode == 'high' else -5, 75 if corner[0]=='+' else -75,
            100 if corner[1]=='+' else -100)


def decode(exe, case, directory):
    seed, mode, order = case
    wav = directory/'wave'
    args = [exe, seed, 'long', *settings(case), 1, 0, 300, 2700,
            'null' if mode=='null' else 'dual', order, 2, 'write', wav]
    proc = subprocess.run(list(map(str, args)), capture_output=True, text=True,
                          timeout=60, check=True)
    truth, *lines = proc.stdout.splitlines()
    logs = proc.stderr.splitlines()
    for rows in (logs, lines):
        checked(''.join(row[0] for row in rows) == order, 'missing or swapped arm')
    arms = []
    for row, log in zip(sorted(lines), sorted(logs), strict=True):
        name, *counts, got = row.split(' ')
        checked(len(counts)==13 and name==log.split()[0], 'fields')
        arms.append([list(map(int, counts)), got, list(map(int, log.split()[1:]))])
    return [case, sha256(wav.read_bytes()).hexdigest(), truth, arms]


def evaluate(row):
    (_, mode, _), _, truth, (stock, candidate) = row
    a, old, flags = stock
    b, new, (eligible, proposal, left, right, edit) = candidate
    checked(len(bytes.fromhex(truth)) == 120, 'payload length')
    checked(len(a)==len(b)==13 and a[:8]==b[:8] and a[8]>0 and b[8]>0,
            'endpoint or front end')
    checked(flags==[eligible,0,0,0,0] and 0<=proposal<=eligible<=1 and
            0<=edit<=min(left,right)<=max(left,right)<=proposal, 'inconsistent votes')
    checked(edit==int(old!=new), 'unaccounted edit')
    if eligible:
        checked(a[:3]==[1,1,1] and a[3]>576 and a[3]%8==0 and a[4]>=2, 'invalid exposure')
    if edit:
        checked(len(bytes.fromhex(new))==len(bytes.fromhex(old))==a[3]//8
                and old[144:]==new[144:], 'outside first block')
        bits = ''.join(f'{u:08b}' for u in bytes.fromhex(new+'4b65a5b2'))
        checked(bits.find(f'{0x4b65a5b2:032b}')==a[3], 'earlier marker')
    pair = label(mode,truth,stock)+label(mode,truth,candidate)
    return pair, Counter(eligible=eligible, proposed=proposal, left=left, right=right,
                         supported=left*right, edits=edit, exposed_exact=eligible*(pair=='EE'),
                         wrong_change=edit*(pair=='WW'), stock_ns=a[8], trial_ns=b[8])


def decision(pairs, counts):
    s = pairs['stress']
    checked(sum(s.values())==20 and sum(pairs['high'].values())==2
            and sum(pairs['null'].values())==2, 'incomplete pilot')
    if pairs['null']['MM']!=2 or pairs['high']['EE']!=2:
        return 'reject control failure'
    if any(s[p] for p in ('EW','EM','MW','WM','ME')) or counts['all']['wrong_change']:
        return 'reject delivery damage'
    if not s['WE']:
        return 'stop no exact gain'
    if not counts['signal']['exposed_exact']:
        return 'inconclusive no exposed preserved exact'
    return 'preliminary pass'


def report(dest):
    pairs, counts = defaultdict(Counter), defaultdict(Counter)
    hashes, messages = set(), {}
    for index, case in enumerate(cases()):
        row = json.loads((dest/f'{index:02d}.json').read_text())
        args, digest, truth, arms = row
        seed, mode, _ = case
        checked(args==case and len(bytes.fromhex(digest))==32 and digest not in hashes,
                'case or waveform')
        hashes.add(digest)
        checked(messages.setdefault(seed, truth)==truth, 'unpaired payload')
        pair, c = evaluate(row)
        if c['proposed'] or 'W' in pair:
            print('event', seed, mode, pair, arms[1][2])
        keys = [mode,'all']
        if mode!='null':
            keys.append('signal')
            if mode!='high':
                keys.append('stress')
        for key in keys:
            pairs[key][pair] += 1
            counts[key].update(c)
    checked(len(hashes)==24 and len(messages)==9, 'coverage')
    for key in pairs:
        print(key,dict(pairs[key]),dict(counts[key]))
    print(decision(pairs,counts))
    return pairs,counts


if __name__ == '__main__':
    if len(sys.argv)!=3:
        raise SystemExit('alternate609.py order523 new-private-output')
    src,out = map(Path,sys.argv[1:])
    build(src,out)
    trial(out/'probe',out/'results',cases,decode)
    report(out/'results')
