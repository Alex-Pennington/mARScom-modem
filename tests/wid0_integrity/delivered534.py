# SPDX-License-Identifier: GPL-3.0-or-later
"""Frozen check on delivered native edits. Two new channels, single, null,
then two previously exposed channels with new noise and payload.
Require an independent exact gain, zero losses, no new wrong or worse
block, untouched controls and original parser endpoint. Stop at six.
"""
from pathlib import Path
import subprocess
from time import process_time, monotonic
from agree534 import ROOT, json, block, outcome, choose
from weak534 import capture, change, source, np


def cases():
    folder = Path('delivered534')
    folder.mkdir(mode=0o700, exist_ok=True)
    exe = folder/'env'
    if not exe.exists():
        code = change(source.split('int main(){')[0], 'void emit(int seed,int order){',
                      'void emit(int seed,int order,double ratio){').replace('1.000020','ratio')
        code += '''
int main(){
    emit(5301117,1,1.000020);
    emit(5310171,1,1.000020);
    for(int j=5341001;j<=5341192;j++)emit(j,1,(j%2)?1.000020:0.999980);
}
'''
        subprocess.run(['g++','-std=c++17','-O2','-static','-ffp-contract=off',
                        '-Iagree526','-x','c++','-','-o',exe], input=code, text=True, check=True)
    env = {}
    for line in subprocess.check_output([exe], text=True).splitlines():
        seed, size, *samples = line.split()
        v = np.array(samples, float).reshape(-1, 2)/np.sqrt(2)
        env[int(seed)] = np.sqrt((v[:54]**2).mean(0)), v[54:].reshape(-1,40,2)
    for anchor, index, sign in [(5301117,2,1), (5310171,1,-1)]:
        pre, template = env[anchor]
        options = []
        for seed in range(5341001,5341193):
            early, blocks = env[seed]
            if seed%2 != int(sign>0) or min(early)<.35:
                continue
            strength = np.sqrt((blocks**2).sum(2).mean(1))
            for j in range(1,len(blocks)-3):
                if min(np.delete(strength,j))<.50:
                    continue
                cost = np.mean((early-pre)**2) + np.mean((blocks[j]-template[index])**2)
                cost += .25*np.mean((blocks[[j-1,j+1]]-template[[index-1,index+1]])**2)
                options.append((cost,seed,j))
        _, seed, j = min(options)
        print('new shape', seed, j, flush=True)
        yield seed, sign, 'dual'
    yield 5341193, 1, 'single'
    yield 5341194, -1, 'null'
    yield 5301117, 1, 'dual'
    yield 5310171, 1, 'dual'


def decide(seed, stock):
    if not all(stock[:3]) or stock[3] != 4*len(stock[-1]) or stock[6] != 1:
        return stock, 'ineligible'
    indices = []
    for i in range(1, stock[3]//40-1):
        _, (first, refined, final) = block(seed, i)
        if refined != final and all(len(set(block(seed,j)[1])) == 1 for j in (i-1,i+1)):
            indices.append(i)
    if len(indices) != 1:
        return stock, 'no isolated interior edit'
    out, result = choose(seed, indices[0])
    if result is None:
        return stock, 'filter veto'
    if out != stock:
        return out, 'replaced'
    return stock, 'retained' if result[-1] else 'vote veto'


def trial(seed):
    p = ROOT/str(seed)
    t, _, _, _, [stock] = json.loads((p/'receiver').read_text())
    start, cpu = monotonic(), process_time()
    out, reason = decide(seed, stock)
    cost = round(process_time()-cpu, 3), round(monotonic()-start, 3)
    ref = (p/'reference').read_text()
    print(seed, t[8], stock[:7], reason, outcome(stock,ref,t[8]), outcome(out,ref,t[8]),
          'Python CPU/wall', cost, flush=True)


if __name__ == '__main__':
    for j,(channel,sign,mode) in enumerate(list(cases())):
        t = [channel,-3,75*sign,20*sign,1,0,450,2550,mode,'0']
        seed = 5341201+j
        capture(t, 1, seed, channel if mode == 'null' else 5341301+j)
        trial(seed)
