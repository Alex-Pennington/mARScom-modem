# SPDX-License-Identifier: GPL-3.0-or-later
"""Stock-only trace on selected 606 pairs, requiring original receipts locally."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

import interior606 as study
from final605 import checked, build
from order523 import change


def receiver(s):
    s = change(study.receiver(s), '        // Deep fades can leave a valid Short', '''
        const auto before606 = refined;
        // Deep fades can leave a valid Short''')
    return change(s, '        if (weak_block && v != refined) break;', r'''
        if(outbits.size()+pending.size()==40 && ip->input_bits==40){
            auto print606=[](const std::vector<int>& bits) {
                std::fputc(' ',stderr);
                for(int j=0;j<40;++j)
                    std::fputc('0'+bits[(j+34)%40],stderr);
            };
            std::fprintf(stderr,"word2 %.12f %d %d %d",bq,alt_wins,int(weak_block),recovery_delay);
            print606(v);
            print606(before606);
            print606(refined);
            std::fputc(10,stderr);
        }
        if (weak_block && v != refined) break;''')


def second(s):
    raw = bytes.fromhex(s)
    checked(len(raw) >= 10, 'short word')
    return ''.join(f'{u:08b}' for u in raw[5:10])


def validate(row, digest, stdout, stderr):
    _, wav_hash, truth, (stock, _) = row
    checked(wav_hash == digest, 'waveform drift')
    ref, line = stdout.splitlines()
    arm, *fields, payload = line.split(' ')
    trace, monitor = stderr.splitlines()
    counts, original, flags = stock
    checked(ref == truth and arm == '0' and len(fields) == 13 and
            list(map(int, fields[:8])) == counts[:8] and payload == original and
            list(map(int, monitor.split())) == [0, *flags], 'stock drift')
    name, quality, alt, weak, delay, *words = trace.split()
    checked(name == 'word2' and len(words) == 3 and words[-1] == second(payload)
            and all(len(w) == 40 and set(w) <= set('01') for w in words), 'bad trace')
    t = second(truth)
    distances = [sum(x != y for x, y in zip(t, word, strict=True)) for word in words]
    return [float(quality), int(alt), int(weak), int(delay)], distances


def trace(exe, receipts):
    roster = list(study.cases())
    for j in (1, 2, 13):
        for i in (2*j, 2*j+1):
            row = json.loads((receipts/f'{i:02d}.json').read_text())
            checked(row[0] == roster[i] and study.evaluate(row)[0] == ('EE' if i%2 else 'WW'),
                    'incorrect receipt')
            seed, mode, _ = row[0]
            with TemporaryDirectory() as tmp:
                wav = Path(tmp)/'wave'
                args = [exe, seed, 'short', 8, 75, 20, study.delay(seed), 0, 300, 2700,
                        mode, '0', 2, 'write', wav]
                r = subprocess.run(list(map(str, args)), check=True, text=True,
                                   capture_output=True, timeout=30)
                digest = sha256(wav.read_bytes()).hexdigest()
                print(seed, mode, *validate(row, digest, r.stdout, r.stderr), flush=True)


if __name__ == '__main__':
    if len(sys.argv) != 4:
        raise SystemExit('stages606.py order523 run606/results new-private-output')
    source, receipts, out = map(Path, sys.argv[1:])
    build(source, out, (study.fixture, study.dip, receiver))
    trace(out/'probe', receipts)
