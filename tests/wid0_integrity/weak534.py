# SPDX-License-Identifier: GPL-3.0-or-later
"""Only confirm a natural SHORT delivery when the full list agrees.
Four disjoint simulated duals plus single and null. No extensions.
Require a new exact delivery and zero newly wrong, lost or changed control
deliveries. No disagreement outside the proposed complete block.
"""
from pathlib import Path
import subprocess
import sys
from time import process_time, monotonic
from audit534 import (ROOT, EPS, EXPOSED, decide, block, evaluate, BANDS,
                      json, np, read, shape, map529, word, unpack, outcome)
from complete534 import guarded
from capture530 import capture
from fades530 import source
from gate530 import decode
from trace529 import marker, change
from suffix532 import dest


def confirm(seed, stock):
    out, reason, detail = decide(seed, stock)
    if reason != 'resumed':
        return stock, reason
    index = stock[4]
    candidates, _, _, best, _, _, _ = detail
    pick = int(best[1])
    rec = read(seed)
    band = evaluate(rec)['blind']['choices'][0][1]
    grid = map529.grid(seed, 'stock', index)
    model = shape(grid, BANDS[band], rec.frequency, grid.lag)
    scores = guarded(model, candidates)
    margin = scores[candidates == pick][0]-scores[candidates != pick].max(0)
    print(seed, 'words', len(candidates), 'margin per thousand', np.round(margin*1000, 6), flush=True)
    if margin.min() <= EPS:
        return stock, 'full list veto'
    # Reconstruct all emitted blocks including the marker from the pre-edit
    # trace and one receiver-derived replacement. Never append marker bits.
    bits = []
    for j in range(out[4]):
        raw = np.fromfile(dest/str(seed)/f'resume.{j}', count=127)
        passes = [word(bits40) for bits40 in raw[7:].astype(int).reshape(3, 40)]
        if j <= index:
            assert tuple(passes) == block(seed, j)[1]
        if j != index and len(set(passes)) != 1:
            return stock, 'outside disagreement'
        bits.extend(decode(pick if j == index else passes[2]))
    end = out[3]
    np.testing.assert_array_equal(bits[:end], unpack(out[-1]))
    np.testing.assert_array_equal(bits[end:end+len(marker)], marker)
    if end < (index+1)*40:
        return stock, 'partial'
    return out, 'confirmed'


def trial(seed):
    p = ROOT/str(seed)
    t, _, _, _, [stock] = json.loads((p/'receiver').read_text())
    cpu, start = process_time(), monotonic()
    out, reason = confirm(seed, stock)
    cost = round(process_time()-cpu, 3), round(monotonic()-start, 3)
    ref = (p/'reference').read_text()
    before, after = [outcome(r, ref, t[8])[0] for r in (stock, out)]
    print(seed, t[8], stock[:7], reason, before, after, out[3], 'python CPU/wall', cost, flush=True)
    return before, after


def cases():
    folder = Path('weak534')
    folder.mkdir(mode=0o700, exist_ok=True)
    exe = folder/'shapes'
    if not exe.exists():
        code = change(source.split('int main(){')[0], 'void emit(int seed,int order){',
                      'void emit(int seed,int order,double ratio){').replace('1.000020','ratio')
        code += '''
int main(){
    emit(5334053,1,1.000020);
    for(int j=5340001;j<=5340384;j++)emit(j,1,(j%2)?1.000020:0.999980);
}
'''
        subprocess.run(['g++','-std=c++17','-O2','-static','-ffp-contract=off',
                        '-Iagree526','-x','c++','-','-o',exe],input=code,text=True,check=True)
    env = {}
    for line in subprocess.check_output([exe], text=True).splitlines():
        seed, size, *data = line.split()
        v = np.array(data, float).reshape(-1, 2)/np.sqrt(2)
        env[int(seed)] = (np.sqrt((v[:54]**2).mean(0)), v[54:].reshape(-1, 40, 2))
    pre, anchor = env.pop(5334053)
    # Use only preamble and path magnitudes, without receiver observations.
    for j, (low, high) in enumerate([(450,2550),(450,2550),(300,2700),(300,2350)]):
        sign = (-1)**j
        options = []
        for seed, (initial, blocks) in env.items():
            if seed%2 != int(sign > 0) or min(initial) < .38 or max(initial) < .64:
                continue
            levels = np.sqrt((blocks**2).sum(2).mean(1))
            for i in range(1, len(blocks)-2):
                if min(np.delete(levels, i)) < .53:
                    continue
                cost = min(np.mean((blocks[i]-target)**2) for target in (anchor[3], anchor[3,:,::-1]))
                cost += 2*(levels[i]-np.sqrt((anchor[3]**2).sum(1).mean()))**2
                options.append((cost, seed, i))
        _, seed, index = min(options)
        env.pop(seed)
        print('shape', seed, index, flush=True)
        yield [seed,-3,75*sign,20*sign,1,0,low,high,'dual','0'],1,5340501+j,5340601+j
    yield [5340385,-3,75,20,1,0,450,2550,'single','0'],1,5340505,5340605
    yield [5340386,-3,-75,-20,1,0,450,2550,'null','0'],1,5340506,5340386


if __name__ == '__main__':
    if sys.argv[1:] == ['check']:
        for seed in EXPOSED:
            left, right = trial(seed)
            assert (left, right) == ('M','E') if seed == 5334201 else left == right
    elif sys.argv[1:] == ['fresh']:
        for args in list(cases()):
            capture(*args)
            trial(args[2])
    else:
        raise ValueError(sys.argv[1:])
