# SPDX-License-Identifier: GPL-3.0-or-later
"""Four new disjoint signal/null pairs near fade 5171190. Freeze the
trial517 arms and compare full-data and guarded scoring at identical
timings and confirmation policy. Keep all trial517 rejection criteria."""
import subprocess
from time import thread_time
import gate516
from choose517 import select, held, digits, shift, offsets, np, unpack
from compare515 import existing


def jobs():
    profile = (gate516.profile.replace('5151006,5151157,5141021', '5171190')
               .replace('6,6,8', '6').replace('group<3', 'group<1')
               .replace('group==1', 'group==0').replace('5161001', '5174001')
               .replace('j<2', 'j<4'))
    name = gate516.root / 'replicate517'
    name.with_suffix('.cpp').write_text(profile)
    subprocess.run(['g++', '-O2', '-std=c++17', '-Inative516', str(name.with_suffix('.cpp')),
                    '-o', str(name)], check=True)
    fades = list(map(int, subprocess.check_output([name], text=True).split()))
    payloads = [s for s in range(5175001, 5176001) if len(gate516.fixture(s)) == 90][:4]
    assert len(set(fades)) == len(payloads) == 4
    for j, fade in enumerate(fades):
        yield payloads[j], fade, 5176001+j, 1+j%2


def full(v, adj, native):
    bits, _, corr, used = native
    stock = digits(bits)[1]
    bank = shift(v)
    a, b = [existing(v, bank(k))[0] for k in offsets(v, adj, bank)[1:]]
    if a != b or np.array_equal(stock, v.d[a]):
        return stock
    return v.d[a] if held(corr, used, stock, v.d[a])[1] > 0 else stock


def compare(t):
    timings = []
    ids = []
    original_read = gate516.read

    def read_block(key, i):
        ids.append(i)
        return original_read(key, i)

    def observe(v, adj, native):
        begin = thread_time()
        word = full(v, adj, native)
        middle = thread_time()
        result, label = select(v, adj, native)
        end = thread_time()
        stock = digits(native[0])[1]
        original = unpack(stock)
        guarded = original if result is None or label == 'base veto' else result
        timings.append((middle-begin, end-middle, original, unpack(word), guarded))
        return result, label

    gate516.select = observe
    gate516.read = read_block
    try:
        gate516.test(t, 'single')
    finally:
        gate516.read = original_read
        gate516.select = select
    if timings:
        assert len(ids) == len(timings)
        ref = gate516.fixture(t[0])
        for i, (a, b, *words) in zip(ids, timings):
            errors = [(int(w, 16)^int(ref[10*i:10*i+10], 16)).bit_count() for w in words]
            print(t[2], i, 'stock/full/guarded', errors, 'same', words[1] == words[2],
                  'thread CPU', round(a, 5), round(b, 5), flush=True)
    gate516.test(t, 'null')


if __name__ == '__main__':
    for signal in jobs():
        compare(signal)
