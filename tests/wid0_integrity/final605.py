# SPDX-License-Identifier: GPL-3.0-or-later
"""Offline WID 0 SHORT pilot. Build inside a private directory after order523."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

from order523 import change

PINS = {
    'bench.cpp': '89e3c6a910fdc4dd6ad6bf785efce6b1fa49c7475487b165fdd72498242a85dd',
    'channel/appe_channel.h': '2222e2b2a03dc1d0d7cc57f512a8cffb391a95b7462cab239a2053b45593c733',
    'm110d/appd_walsh.h': 'ec0790d586ff1b330d68a6cb005dc648897d9e0b28068b754d9d250ccab8a061',
}


def checked(cond, message):
    if not cond:
        raise ValueError(message)


def cases():
    for i in range(40):
        if i < 32:
            j = i // 2
            mode = ('dip15' if j < 8 else 'dip18') if (i % 2 == 0) else 'dual'
            # Counterbalance which arm goes first within both matched strata.
            order = '01' if (j + i) % 2 == 0 else '10'
        else:
            j, mode = i - 16, 'clean' if i < 36 else 'null'
            order = '10' if i % 2 else '01'
        yield [26123100 + j, mode, order]


def fixture(s):
    s = change(s, 'inline int draw_order;', '''inline int draw_order, dip605;
inline int exposed605, votes605, changed605;''')
    s = change(s, 'int size=small ? 12+int(rng.uniform()*49) : 120;',
               'int size=15-(seed&1);')
    s = change(s, 'auto audio=appe::apply(burst(payload,0),kSampleRate,cfg,stats);',
               '''dip605=mode=="dip15" ? 15 : mode=="dip18" ? 18 : 0;
    auto tx=burst(payload,0);
    auto audio=mode=="clean" ? tx : appe::apply(tx,kSampleRate,cfg,stats);''')
    s = change(s, '        auto w=stamp(CLOCK_MONOTONIC),c=stamp();',
               '''        const auto frozen605=audio;
        exposed605=changed605=0; votes605=-1;
        auto w=stamp(CLOCK_MONOTONIC),c=stamp();''')
    return change(s, '        rusage u{};', '''        if(audio!=frozen605)return 5;
        std::fprintf(stderr,"%c %d %d %d\\n",*arm,exposed605,votes605,changed605);
        rusage u{};''')


def dip(s):
    return change(s, '    // E.5.5: noise power', '''
    // Both lengths generate four 40-bit words. End-relative nominal
    // timing belongs only to the fixture. Leave the noise reference alone.
    if(dip605){
        constexpr int length=40*32*4, edge=128;
        const int start=int(y.size())-fs/5-2*length;
        if(start<0 || fs!=9600) std::abort();
        const double scale=std::pow(10.0,-dip605/20.0);
        for(int u=0;u<length;++u){
            const int k=std::min(std::min(u,length-1-u),edge);
            y[start+u]*=1-(1-scale)*0.5*(1-std::cos(kPi*k/edge));
        }
    }
    // E.5.5: noise power''')


def receiver(s):
    # Keep the stock path through the first marker. Log an alternative
    # only when recovery actually changes the incoming refined bits.
    s = change(s, 'const std::vector<int>& original, int increment) {',
               'const std::vector<int>& original, int increment, int& votes) {')
    start = s.index('    auto predict=[&]')
    end = s.index('    if(best.second!=initial)', start)
    part = change(s[start:end], 'double err=0;', 'std::array<double,2> err{};')
    part = change(part, 'err+=std::norm', 'err[i%2]+=std::norm')
    part = change(part, 'return 1-err/(energy[timing_radius+offset]+1e-12);',
                  'return err;')
    s = s[:start]+part+r'''
    if(best.second!=initial){
        changes++;
        if(use_predict){
            votes=0;
            for(int delta=-1;delta<=1;++delta){
                const auto a=predict(initial,delta);
                const auto b=predict(best.second,delta);
                votes+=(a[0]<b[0] && a[1]<b[1]);
            }
        }
    }
'''+s[s.index('    std::vector<int> result(channels);', end):]
    s = change(s, '    std::vector<int> outbits;', '''
    struct Edit605 {size_t at; int votes; std::vector<int> previous;};
    std::vector<Edit605> edits605;
    std::vector<int> outbits;''')
    s = change(s, '            if (recovery_delay)\n                refined = walsh_recover',
               '''            if (recovery_delay) {
                int votes=-1;
                const auto previous=refined;
                refined = walsh_recover''')
    s = change(s, 's1, s2, code, refined, ip->increment);',
               '''s1, s2, code, refined, ip->increment,votes);
                if(previous!=refined)
                    edits605.push_back({outbits.size()+pending.size(),votes,previous});
            }''')
    return change(s, '    long nb = r.eom ?', '''
    if(w.waveform==0 && w.interleaver==1 && r.eom && r.eom_bit>0 && r.eom_bit%8==0){
        for(const auto& edit:edits605){
            if(edit.at!=size_t((r.eom_bit-1)/40)*40) continue;
            if(edit.at+40>outbits.size()) std::abort();
            auto trial=outbits;
            for(int j=0;j<40;++j)
                trial[edit.at+j]=edit.previous[(j+34)%40];
            ++exposed605;
            votes605=edit.votes;
            changed605=!std::equal(outbits.begin(),outbits.begin()+r.eom_bit,trial.begin());
            if(use_predict && changed605 && edit.votes>=2){
                RxResult check{};
                if(walsh_find_eom(trial,check) && check.eom_bit==r.eom_bit){
                    ++blocked;
                    outbits.swap(trial);
                }
            }
        }
    }
    long nb = r.eom ?''')


def build(src, dst, transforms=(fixture, dip, receiver)):
    for name, want in PINS.items():
        checked(hashlib.sha256((src/name).read_bytes()).hexdigest() == want, name)
    dst.mkdir(mode=0o700)
    for name in ('channel', 'm110d'):
        shutil.copytree(src/name, dst/name)
    for name, fn in zip(PINS, transforms, strict=True):
        (dst/name).write_text(fn((src/name).read_text()))
    subprocess.run(['g++', '-std=c++17', '-O2', '-pthread', '-static', '-s',
                    '-ffp-contract=off', '-Wl,--build-id=none', '-I'+str(dst),
                    '-DM110D_WALSH_FING_THR=2.0', str(dst/'bench.cpp'),
                    '-o', str(dst/'probe')], check=True, timeout=90)


def collect(exe, case, directory, delay=2):
    seed, mode, order = case
    wav = directory/'wave'
    args = [exe, seed, 'short', 8, 75, 20, delay, 0, 300, 2700, mode, order, 2, 'write', wav]
    proc = subprocess.run(list(map(str, args)), capture_output=True, text=True,
                          timeout=45, check=True)
    truth, *lines = proc.stdout.splitlines()
    logs = proc.stderr.splitlines()
    for rows in (logs, lines):
        checked(''.join(row[0] for row in rows) == order, 'missing or swapped arm')
    arms = []
    for row, log in zip(sorted(lines), sorted(logs), strict=True):
        name, *counts, got = row.split(' ')
        checked(len(counts) == 13 and name == log.split()[0], 'fields')
        arms.append([list(map(int, counts)), got, list(map(int, log.split()[1:]))])
    return [case, hashlib.sha256(wav.read_bytes()).hexdigest(), truth, arms]


def trial(exe, dest, roster=cases, decode=collect):
    dest.mkdir(mode=0o700, exist_ok=True)
    for index, case in enumerate(roster()):
        result = dest/f'{index:02d}.json'
        if result.exists():
            checked(json.loads(result.read_text())[0] == case, 'different case')
            continue
        with TemporaryDirectory(dir=dest) as tmp:
            row = decode(exe, case, Path(tmp))
            f = Path(tmp)/'new'
            f.write_text(json.dumps(row))
            f.rename(result)
        print('completed', index, flush=True)


def label(mode, truth, arm):
    counts, got, _ = arm
    if not counts[2]:
        return 'M'
    if mode != 'null' and counts[:4] == [1, 1, 1, len(truth)*4] and got == truth:
        return 'E'
    return 'W'


def fragment(truth, got):
    """After decoding only. Never treat missing bits as correct."""
    t, b = bytes.fromhex(truth), bytes.fromhex(got)
    marker = bytes.fromhex('4b65a5b2')
    def errors(x, y):
        return sum((u ^ v).bit_count() for u, v in zip(x, y))
    return (len(b), errors(t, b), errors(marker, b[len(t):]),
            max(0, len(t)+len(marker)-len(b)))


def evaluate(row, *, interior=False):
    (seed, mode, _), _, truth, (a, b) = row
    checked(len(bytes.fromhex(truth)) == 15-seed%2, 'length')
    stock, old, (exposed, base_vote, changed) = a
    trial_counts, new, (seen, votes, altered) = b
    checked(stock[:7] == trial_counts[:7], 'acquisition, endpoint or search changed')
    checked(exposed == seen and changed == altered and base_vote == -1
            and 0 <= changed <= exposed <= 1 and stock[7] == 0, 'exposure')
    limit = 8 if interior else 4
    checked(votes in range(limit) if exposed else votes == -1, 'vote count')
    # For the interior-word study, bits 0,1,2 signal offsets -1,0,+1.
    eligible = votes in (3, 6, 7) if interior else votes >= 2
    checked(stock[5] >= stock[6] >= exposed and stock[8] > 0 and trial_counts[8] > 0,
            'invalid counters')
    checked(trial_counts[7] == int(old != new), 'untracked edit')
    if not stock[2]:
        checked(old == new and not exposed, 'changed incomplete bytes')
    if exposed:
        checked(stock[:3] == [1, 1, 1] and stock[3] > 0 and stock[3] % 8 == 0, 'invalid EOM')
        if interior:
            checked(stock[6] == 1 and changed and stock[3] > 80, 'not one interior edit')
    if old != new:
        checked(changed and eligible and len(old) == len(new) == stock[3]//4, 'illegal edit')
        first = ((stock[3]-1)//40)*10
        if interior:
            indices = {i//10 for i, (u, v) in enumerate(zip(old, new)) if u != v}
            checked(len(indices) == 1 and 0 < min(indices) < first//10, 'outside interior')
        else:
            checked(old[:first] == new[:first], 'earlier bytes changed')
        bits = ''.join(format(c, '08b') for c in bytes.fromhex(new+'4b65a5b2'))
        checked(bits.find(format(0x4b65a5b2, '032b')) == stock[3], 'earlier marker')
    pair = label(mode, truth, a)+label(mode, truth, b)
    return pair, [stock[5], stock[6], exposed, changed, int(bool(changed and pair[0]=='E')),
                  int(eligible), trial_counts[7], stock[8], trial_counts[8]]


def report(dest, roster=cases, analyze=evaluate):
    from collections import Counter, defaultdict
    groups, totals = defaultdict(Counter), defaultdict(lambda: [0]*9)
    hashes, messages = set(), {}
    for index, case in enumerate(roster()):
        seed, mode, _ = case
        row = json.loads((dest/f'{index:02d}.json').read_text())
        args, digest, payload, arms = row
        checked(case == args and len(digest) == 64 and digest not in hashes, 'case or waveform')
        hashes.add(digest)
        checked(payload == messages.setdefault(seed, payload), 'unpaired message')
        pair, counters = analyze(row)
        if mode != 'null' and pair == 'MM':
            print('fragment', seed, mode, fragment(payload, arms[0][1]))
        if counters[2] or counters[6] or 'W' in pair:
            print('event', seed, mode, pair, arms[1][2], counters[6])
        for key in (mode, 'all'):
            groups[key][pair] += 1
            totals[key] = [a+b for a, b in zip(totals[key], counters, strict=True)]
    checked(len(hashes) == 40 and len(messages) == 24, 'incomplete pilot')
    for key in groups:
        print(key, dict(groups[key]), totals[key])
    return groups, totals


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit('final605.py order523 new-private-output')
    source, out = map(Path, sys.argv[1:])
    build(source, out)
    trial(out/'probe', out/'results')
    report(out/'results')
