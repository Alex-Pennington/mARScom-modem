# SPDX-License-Identifier: GPL-3.0-or-later
"""Blind common-chip channel estimation on native WID 0 RAKE observations."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys

import flank607
from final605 import build as compile_pair, checked, collect, label, trial
from interior606 import dip
from order523 import change


def cases():
    for seed, mode, order in flank607.cases():
        yield [seed+200, mode, order]


def fixture(s):
    s = change(flank607.fixture(s), 'inline bool arm607;', 'inline bool arm608;')
    s = change(s, "arm607=*arm=='1';", "arm608=*arm=='1';")
    s = change(s, 'inline int requested607, eligible607, left607, right607, search607, proposed607, applied607;',
               'inline int eligible608, same608, different608, edit608;')
    s = change(s, 'requested607=eligible607=left607=right607=search607=proposed607=applied607=0;',
               'eligible608=same608=different608=edit608=0;')
    return change(s, r'''"%c %d %d %d %d %d %d %d\n",*arm,requested607,eligible607,
                     left607,right607,search607,proposed607,applied607''',
                  r'''"%c %d %d %d %d\n",*arm,eligible608,same608,different608,edit608''')


OBSERVE = '''
        if (!weak_block && bq<0.32 && ip->input_bits==40 &&
            v!=before608 && before608==refined) {
            Retry608 option{outbits.size()+pending.size(),refined,{},{}};
            if (arm608) {
                auto alternate = [&](int radius) {
                    std::vector<double> soft(nbits), u, z;
                    for(int i=0; i<nsym; ++i) {
                        double m[4]{};
                        for(int o=0; o<NF; ++o) {
                            if(!used[i][o]) continue;
                            cplx g{};
                            double weight=0;
                            for(int j=std::max(0,i-radius); j<=std::min(nsym-1,i+radius); ++j) {
                                if(j==i) continue;
                                const double w=radius+1-std::abs(i-j);
                                for(int d=0; d<4; ++d) g+=0.25*w*corr[j][4*o+d];
                                weight+=w;
                            }
                            if(weight<=0) continue;
                            for(int d=0; d<4; ++d)
                                m[d]+=std::real(corr[i][4*o+d]*std::conj(g))/weight;
                        }
                        soft[2*i]=std::max(m[0],m[1])-std::max(m[2],m[3]);
                        soft[2*i+1]=std::max(m[0],m[2])-std::max(m[1],m[3]);
                    }
                    std::vector<double> input(nbits);
                    for(int k=0;k<nbits;++k)
                        input[k]=soft[(long(k)*ip->increment)%nbits];
                    if(!depuncture(input,ip->input_bits,*wp,u,z)) std::abort();
                    return walsh_closed_path(u,z,code);
                };
                option.near=alternate(5);
                option.far=alternate(11);
            }
            options608.push_back(std::move(option));
        }
'''


APPLY = '''
    if (r.eom && w.waveform==0 && w.interleaver==1 && r.eom_bit>0 && r.eom_bit%8==0) {
        const size_t last=(r.eom_bit-1)/40;
        const Retry608* chosen=nullptr;
        for(const auto& opt:options608) {
            if(!opt.at || opt.at/40>=last) continue;
            if(chosen) { chosen=nullptr; break; }
            chosen=&opt;
        }
        if(chosen) {
            ++eligible608;
            if(arm608 && chosen->near==chosen->far) {
                ++same608;
                if(chosen->near!=chosen->stock) {
                    ++different608;
                    auto test=outbits;
                    for(int i=0;i<40;++i)
                        test[chosen->at+i]=chosen->near[(i+34)%40];
                    RxResult verify{};
                    if(walsh_find_eom(test,verify) && verify.eom_bit==r.eom_bit) {
                        ++edit608;
                        outbits.swap(test);
                    }
                }
            }
        }
    }
'''


def receiver(s):
    s = change(s, '    std::vector<int> outbits;', '''
    struct Retry608 { size_t at; std::vector<int> stock,near,far; };
    std::vector<Retry608> options608;
    std::vector<int> outbits;''')
    s = change(s, '        // Deep fades can leave a valid Short', '''
        const auto before608=refined;
        // Deep fades can leave a valid Short''')
    s = change(s, '        v = std::move(refined);', OBSERVE+'        v = std::move(refined);')
    return change(s, '    long nb = r.eom ?', APPLY+'    long nb = r.eom ?')


def build(src, dest):
    compile_pair(src, dest, (fixture, dip, receiver))


def decode(exe, case, directory):
    return collect(exe, case, directory, delay=0.5 if case[0] < 26123508 else 2)


def evaluate(row):
    (seed, mode, _), _, truth, (stock, trial) = row
    a, old, flags = stock
    b, new, (eligible, same, different, edit) = trial
    checked(len(bytes.fromhex(truth)) == 15-seed%2, 'length')
    checked(a[:8] == b[:8] and len(a) == len(b) == 13, 'front end or endpoint drift')
    checked(0 <= edit <= different <= same <= eligible <= 1 and
            flags == [eligible, 0, 0, 0], 'invalid agreement')
    checked(a[5] >= a[6] >= 0 and a[7] == 0 and a[8] > 0 and b[8] > 0,
            'invalid counters')
    checked(edit == int(old != new), 'unaccounted edit')
    if eligible:
        checked(a[:3] == [1, 1, 1] and a[3] > 80 and a[3]%8 == 0, 'invalid endpoint')
    if edit:
        checked(len(old) == len(new) == a[3]//4, 'edited length')
        indices = {i//10 for i, (x, y) in enumerate(zip(old, new)) if x != y}
        checked(len(indices) == 1 and 0 < min(indices) < (a[3]-1)//40, 'outside interior')
        bits = ''.join(f'{u:08b}' for u in bytes.fromhex(new+'4b65a5b2'))
        checked(bits.find(f'{0x4b65a5b2:032b}') == a[3], 'earlier marker')
    pair = label(mode, truth, stock)+label(mode, truth, trial)
    return pair, Counter(eligible=eligible, agreed=same, different=different,
                         edits=edit, exposed_exact=eligible*(pair=='EE'),
                         wrong_change=edit*(pair=='WW'), stock_ns=a[8], trial_ns=b[8])


def decision(pairs, counts):
    signals, noise = pairs['signal'], pairs['null']
    checked(sum(signals.values()) == 36 and sum(noise.values()) == 4, 'incomplete pilot')
    if noise['MM'] != 4 or pairs['clean']['EE'] != 4:
        return 'reject control failure'
    if any(signals[p] for p in ('EW', 'EM', 'MW', 'WM', 'ME')) or counts['all']['wrong_change']:
        return 'reject delivery damage'
    if not counts['all']['eligible']:
        return 'inconclusive: no eligible word'
    if not signals['WE']:
        return 'stop: no exact gain'
    if not counts['signal']['exposed_exact']:
        return 'inconclusive: no exposed preserved exact'
    return 'preliminary pass'


def report(dest, roster=cases):
    pairs, counts = defaultdict(Counter), defaultdict(Counter)
    hashes, messages = set(), {}
    for index, case in enumerate(roster()):
        row = json.loads((dest/f'{index:02d}.json').read_text())
        args, digest, truth, (a, b) = row
        seed, mode, _ = case
        checked(args == case and len(bytes.fromhex(digest)) == 32 and digest not in hashes,
                'case or waveform')
        hashes.add(digest)
        checked(messages.setdefault(seed, truth) == truth, 'unpaired payload')
        pair, c = evaluate(row)
        if c['eligible'] or 'W' in pair:
            print('event', seed, mode, pair, b[2])
        keys = [mode, 'all']
        if mode != 'null':
            keys.append('signal')
        for key in keys:
            pairs[key][pair] += 1
            counts[key].update(c)
    checked(len(hashes) == 40 and len(messages) == 16, 'coverage')
    for key in pairs:
        print(key, dict(pairs[key]), dict(counts[key]))
    print(decision(pairs, counts))
    return pairs, counts


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit('common608.py order523 new-private-output')
    src, out = map(Path, sys.argv[1:])
    build(src, out)
    trial(out/'probe', out/'results', cases, decode)
    report(out/'results')
