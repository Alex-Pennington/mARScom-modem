"""Check the 642 stock traces and sign controls without running a decoder."""
import json
from pathlib import Path
import sys

from inversion642 import metrics, require, native

MARK = bytes.fromhex('d2a6a54d')
INVERTED = bytes(x ^ 255 for x in MARK)
TARGET = '66375dce2701781b8dde951e6875b7ca489ef481e82dcddebdd769092ee3f068'
FAILURES = {'target_-2': (1600, 1440, 180), 'g1_-1.75': (1600, 1600, 270),
            'g2_-1.75': (1598, 1598, 270)}
OFFLINE = {'target_-2', 'g1_-2', 'g2_-2'}


def read(root, source):
    return [json.loads(line) for line in (root/(source+'.jsonl')).read_text().splitlines()]



def parity_check():
    # Mirror append_fec_bit at the pinned source. Test all possible register
    # contents, then bound the effect of the real zero start and six tail bits.
    def tap(state, mask):
        return (state & mask).bit_count() & 1

    for mask, expected in ((0x5b, 1), (0x79, 1), (0x5a, 0)):
        require(all(tap(s, mask) ^ tap(s ^ 127, mask) == expected for s in range(128)),
                'odd taps and even-weight control')
    def coded(bits):
        state = 0
        for bit in bits + [0]*6:
            state = (state >> 1) | (bit << 6)
            yield tap(state, 0x5b)
            yield tap(state, 0x79)
    # By linearity, the difference between any information word and its
    # complement is the encoding of all ones. Compare with a full sign flip.
    n = 8*(200+4)
    mismatches = [i for i, b in enumerate(coded([1]*n)) if b != 1]
    require(all(i < 12 or i >= 2*n for i in mismatches), 'interior polarity')
    print('sign vs complementary information, coded boundary differences', mismatches)


def check(root):
    rows = read(root, 'records') + read(root, 'corrected')
    tags = {f'g{j}_{l}' for j in range(3) for l in ('None', '-2', '-1.75')}
    tags.update(('target_-2', 'target_-1.75'))
    require({r['tag'] for r in rows} == tags and len(rows) == len(tags), 'roster')
    require(len(set(r['rendered'] for r in rows)) == len(rows), 'waveform duplicate')
    for row in rows:
        tag = row['tag']
        if tag == 'target_-2':
            require(row['seed'] == 173208 and row['rendered'] == TARGET, 'target waveform mismatch')
        directory = root/tag
        require(native.digest((directory/'test.wav').read_bytes()) == row['rendered'], tag+' replay')
        expected = (directory/'payload').read_bytes()
        t = row['trace']
        good = tag not in FAILURES
        raw_errors, final_errors, length = FAILURES.get(tag, (0, 0, 200))
        for path in ('whole', 'stream'):
            a, b = [(directory/f'{arm}.{path}.bin').read_bytes() for arm in ('rx', 'trace')]
            require(a == b and metrics(a, expected) == row['output'][path], tag+' bytes')
            require(len(a) == length and row['output'][path]['errors'] == final_errors,
                    tag+' length/errors')
            for field in ('ok', 'exact', 'eom'):
                require(t['fields'][path+'_'+field] == str(int(good)), tag+' '+field)
        raw = [bytes.fromhex(l.split('bytes=')[1]) for l in (directory/'trace.log').read_text().splitlines()
               if l.startswith('L629CUT ')]
        require(len(raw) == len(t['cuts']), 'cut count')
        for path in ('file', 'stream'):
            data = next(x for x, c in zip(raw, t['cuts']) if c['path'] == path)
            require(metrics(data, expected)['errors'] == raw_errors, tag+' before cut')
            require(data[200:204] == (MARK if good else INVERTED), tag+' EOM polarity')
        if tag == 'g2_-1.75':
            data = (directory/'rx.whole.bin').read_bytes()
            preserved = [8*i+j for i, (a, b) in enumerate(zip(data, expected))
                         for j in range(8) if not (a ^ b) & (1 << j)]
            require(preserved == [1, 2], 'residual after complement')
        no_feed = not any('L629FEED' in l for l in t['native'])
        require(no_feed == (tag in OFFLINE) == (t['fields']['sync_at'] == '-1.000'), tag+' path')
        gates = [dict(s.split('=') for s in l.split()[2:]) for l in t['gates'] if 'L629GATE' in l]
        require(len(gates) == 2, tag+' gate count')
        for g in gates:
            require((float(g['quality']) >= float(g['threshold'])) == good and
                    float(g['min']) >= float(g['blockthreshold']), tag+' quality')
            if not good:
                require(g['acq'] == '1' and g['countdown'] == '-1' and g['seq'] == '0',
                        tag+' marker protection')
        print(tag, length, final_errors, 'offline' if no_feed else 'stream feed',
              'margin dB', round(float(gates[0]['quality'])-float(gates[0]['threshold']), 6))
    controls = read(root, 'polarity')
    require(len(controls) == 2 and {r['tag'] for r in controls} == {'target_-2', 'g1_-1.75'},
            'sign roster')
    for row in controls:
        directory = root/row['tag']
        require(all(row['identical']) and len(row['gates']) == 2, 'sign reports')
        for path, gate in zip(('whole', 'stream'), row['gates']):
            data = [(directory/f'{arm}.{path}.bin').read_bytes()
                    for arm in ('rx', 'negative-rx', 'negative-trace')]
            require(data[0] == data[1] == data[2] and ' success=0 ' in gate, 'sign changed')
    return controls


if __name__ == '__main__':
    parity_check()
    controls = check(Path(sys.argv[1]))
    for r in controls:
        print(r['tag'], 'negated input, byte identity by path', r['identical'])
