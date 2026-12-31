# SPDX-License-Identifier: GPL-3.0-or-later
"""Buffered WID 0 neighbor delay pilot. See flank607-plan.md for the controls."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys

import final605 as baseline
from final605 import checked
from interior606 import dip
from order523 import change


def cases():
    for j in range(16):
        modes = ('half', 'dual', 'singleDip', 'single') if j < 8 else (
            'clean' if j < 12 else 'null',)
        for k, mode in enumerate(modes):
            yield [26123300+j, mode, '10' if (j+k) % 2 else '01']


def fixture(s):
    s = change(baseline.fixture(s), 'inline int exposed605, votes605, changed605;',
               '''inline bool arm607;
inline int requested607, eligible607, left607, right607, search607, proposed607, applied607;''')
    s = change(s, 'if(mode=="single")', 'if(mode=="single" || mode=="singleDip")')
    s = change(s, 'mode=="dip15" ? 15 : mode=="dip18" ? 18 : 0',
               '(mode=="half" || mode=="singleDip") ? 18 : 0')
    s = change(s, "use_predict=*arm=='1';", "use_predict=false; arm607=*arm=='1';")
    s = change(s, 'exposed605=changed605=0; votes605=-1;', '''
        requested607=eligible607=left607=right607=search607=proposed607=applied607=0;''')
    return change(s, r'"%c %d %d %d\n",*arm,exposed605,votes605,changed605',
                  r'''"%c %d %d %d %d %d %d %d\n",*arm,requested607,eligible607,
                     left607,right607,search607,proposed607,applied607''')


def estimator(s):
    # Use exactly the same re-encoding, pulse, timebase and polarity as
    # the pinned search. Extract only template synthesis, never its ranking.
    begin = s.index('constexpr int channels = 40;', s.index('inline std::vector<int> walsh_recover'))
    end = s.index('        std::fill(explained.begin()', begin)
    src = change(s[begin:end], 'std::abs(delay) + timing_radius', '7 + timing_radius')
    src = change(src, 'if (count < step) return original;', 'if (count < step) return -1;')
    src = change(src, '    std::vector<double> explained(alignments);', '')
    src = change(src, '    auto score = [&](uint64_t word) {', '''
    uint64_t word = 0;
    for (int j=0; j<channels; ++j) word |= uint64_t(bits[j]) << j;
    {''')
    return '''
struct Window607 {
    long block;
    double timing;
    bool stable, no_delay;
    std::vector<int> bits;
    std::vector<double> s1, s2;
};

inline double gain607(const WalshInput& in, long block, double timing, int delay,
                      const ConvCode& code, const std::vector<int>& bits, int increment) {
    ''' + src + '''
    }
    const auto& y = received[timing_radius];
    const int width = kWalshLen * in.sps / stride;
    // Use complete Walsh symbols 1..36 (zero based), common across lags.
    const int start = width - first/stride;
    if (start < 0 || start + 36*width > count) return -1;
    double one=0, two=0, total=0;
    for (int tile=start; tile<start+36*width; tile+=4*width) {
        for (int fold=0; fold<2; ++fold) {
            double aa=0, bb=0;
            cplx ab{}, ay0{}, by0{};
            for (int j=fold; j<4; j+=2) {
                for (int k=tile+j*width; k<tile+(j+1)*width; ++k) {
                    aa += std::norm(a[k]);
                    bb += std::norm(b[k]);
                    ab += std::conj(a[k])*b[k];
                    ay0 += std::conj(a[k])*y[k];
                    by0 += std::conj(b[k])*y[k];
                }
            }
            const double det = aa*bb - std::norm(ab);
            if (!(aa>0 && det>1e-12*aa*bb)) return -1;
            const cplx single = ay0/aa;
            const cplx direct = (bb*ay0-ab*by0)/det;
            const cplx echo = (aa*by0-std::conj(ab)*ay0)/det;
            for (int j=1-fold; j<4; j+=2) {
                for (int k=tile+j*width; k<tile+(j+1)*width; ++k) {
                    total += std::norm(y[k]);
                    one += std::norm(y[k]-single*a[k]);
                    two += std::norm(y[k]-direct*a[k]-echo*b[k]);
                }
            }
        }
    }
    return total>0 ? (one-two)/total : -1;
}

inline int lag607(const WalshInput& in, const Window607& w, const ConvCode& code, int inc) {
    double best=0.02;
    int lag=0;
    for (int d : {-7,-6,-5,-4,4,5,6,7}) {
        double gain = gain607(in,w.block,w.timing,d,code,w.bits,inc);
        if (!std::isfinite(gain) || gain == -1) return 0;
        if (gain > best) { lag=d; best=gain; }
        else if (gain == best) lag=0;
    }
    return lag;
}

'''


RETRY = '''
    if (w.waveform==0 && w.interleaver==1 && r.eom && r.eom_bit>0 &&
        r.eom_bit%8==0 && !search607) {
        const size_t last = (r.eom_bit-1)/40;
        size_t chosen=0;
        int options=0;
        for (size_t j=1; j<last && j+1<windows607.size(); ++j) {
            if (!windows607[j].no_delay) continue;
            ++requested607;
            if (!windows607[j-1].stable || !windows607[j+1].stable) continue;
            chosen=j;
            ++options;
        }
        if (options==1) {
            ++eligible607;
            if (arm607) {
                left607=lag607(in,windows607[chosen-1],code,ip->increment);
                right607=lag607(in,windows607[chosen+1],code,ip->increment);
                if (left607 && left607==right607) {
                    const auto& t=windows607[chosen];
                    search607=1;
                    const auto v607=walsh_recover(in,t.block,t.timing,left607,
                                                   t.s1,t.s2,code,t.bits,ip->increment);
                    if (v607!=t.bits) {
                        proposed607=1;
                        auto trial=outbits;
                        for (int k=0; k<40; ++k)
                            trial[chosen*40+k]=v607[(k+34)%40];
                        RxResult check{};
                        if (walsh_find_eom(trial,check) && check.eom_bit==r.eom_bit) {
                            applied607=1;
                            outbits.swap(trial);
                        }
                    }
                }
            }
        }
    }
'''


def receiver(s):
    anchor = 'inline void decode_walsh('
    s = change(s, anchor, estimator(s)+anchor)
    s = change(s, '    std::vector<int> outbits;', '''    std::vector<Window607> windows607;
    std::vector<int> outbits;''')
    s = change(s, '        // Deep fades can leave a valid Short', '''
        const auto before607=refined;
        bool missing607=false;
        // Deep fades can leave a valid Short''')
    s = change(s, '            if (recovery_delay)\n                refined = walsh_recover',
               '''            missing607 = !recovery_delay;
            if (recovery_delay)
                refined = walsh_recover''')
    s = change(s, '        v = std::move(refined);', '''
        if (ip->input_bits==40)
            windows607.push_back({pos-nsym*kWalshLen, recovery_timing,
                !weak_block && v==before607 && before607==refined, missing607,
                refined, s1, s2});
        v = std::move(refined);''')
    return change(s, '    long nb = r.eom ?', RETRY+'    long nb = r.eom ?')


def build(src, dst):
    baseline.build(src, dst, (fixture, dip, receiver))


def decode(exe, case, directory):
    return baseline.collect(exe, case, directory, delay=0.5 if case[0]<26123308 else 2)


def evaluate(row):
    (seed, mode, _), _, truth, (stock, trial) = row
    a, old, flags = stock
    b, new, (requests, eligible, left, right, search, proposal, edit) = trial
    checked(len(bytes.fromhex(truth)) == 15-seed%2, 'length')
    checked(a[:5] == b[:5] and len(a) == len(b) == 13, 'front end or endpoint drift')
    checked(0 <= eligible <= requests <= 1 and flags == [requests, eligible, 0, 0, 0, 0, 0],
            'stock mismatch')
    checked(a[5] >= a[6] >= 0 and a[7] == b[7] == 0 and a[8] > 0 and b[8] > 0,
            'invalid counters')
    checked(all(abs(v) in (0, 4, 5, 6, 7) for v in (left, right)) and
            (eligible or not (left or right)), 'invalid neighbors')
    checked(search == int(left == right != 0) and 0 <= edit <= proposal <= search
            and a[5]+search == b[5] and a[6]+proposal == b[6], 'unaccounted search')
    checked(edit == int(old != new), 'unaccounted edit')
    if requests:
        checked(a[:3] == [1, 1, 1] and a[3] > 80 and a[3]%8 == 0, 'invalid endpoint')
    if edit:
        checked(len(old) == len(new) == a[3]//4, 'edited length')
        indices = {i//10 for i, (x, y) in enumerate(zip(old, new)) if x != y}
        checked(len(indices) == 1 and 0 < min(indices) < (a[3]-1)//40, 'outside interior')
        bits = ''.join(f'{u:08b}' for u in bytes.fromhex(new+'4b65a5b2'))
        checked(bits.find(f'{0x4b65a5b2:032b}') == a[3], 'earlier marker')
    pair = baseline.label(mode, truth, stock)+baseline.label(mode, truth, trial)
    return pair, Counter(requests=requests, eligible=eligible, searches=search,
                         proposals=proposal, edits=edit, exposed_exact=search*(pair=='EE'),
                         wrong_change=edit*(pair=='WW'), stock_ns=a[8], trial_ns=b[8])


def decision(pairs, counts):
    signals, noise = pairs['signal'], pairs['null']
    checked(sum(signals.values()) == 36 and sum(noise.values()) == 4, 'incomplete pilot')
    if counts['single']['searches'] or counts['singleDip']['searches']:
        return 'reject single-path activation'
    if noise['MM'] != 4 or pairs['clean']['EE'] != 4:
        return 'reject control failure'
    if any(signals[p] for p in ('EW', 'EM', 'MW', 'WM', 'ME')) or counts['all']['wrong_change']:
        return 'reject delivery damage'
    if not counts['all']['searches']:
        return 'inconclusive: no extra search'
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
        if c['requests'] or 'W' in pair:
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
        raise SystemExit('flank607.py order523 new-private-output')
    src, out = map(Path, sys.argv[1:])
    build(src, out)
    baseline.trial(out/'probe', out/'results', cases, decode)
    report(out/'results')
