# SPDX-License-Identifier: GPL-3.0-or-later
"""Identify the first stopping condition on the 603bo pair and a strong control."""
from prefix603bo import GROUPS,Path,sys,design,run,TemporaryDirectory,pack,score
from exposed603bf import build,change,observe


def instrument(s):
    s = observe(s)
    for tag,key in [
        ('input','if (pos + (long)nsym * kWalshLen > in.max_sym) { r.end_by_input = true; break; }'),
        ('weak','if (weak_block && (r.blocks_decoded == 0 || !pending.empty())) break;'),
        ('disagree','if (weak_block && v != refined) break;'),
        ('marker','if (walsh_find_eom(outbits, r)) break;')]:
        log = r'std::fprintf(stderr,"Stop %d %s %d %d\n",int(use_predict),"'+tag+'",r.blocks_decoded,int(pending.size()));'
        s = change(s,key,key.replace('break;', '{'+log+' break;}'))
    key = '        const bool weak_block = bq < 0.25;'
    return change(s,key,key+r'''
        std::fprintf(stderr,"Check %d %ld %.12g %d\n",int(use_predict),pos,bq,alt_wins);
''')


def unpack(word):
    return ''.join(str((word>>((k-6)%40))&1) for k in range(40))


def audit(log,k,arm,truth):
    def rows(tag):
        return [l.split()[2:] for l in log if l.startswith(f'{tag} {k} ')]
    (reason,count,pending), = rows('Stop')
    stages,checks = rows('Stage'),rows('Check')
    n = int(count)
    assert n==arm[4] and n<=len(stages)<=len(checks)
    assert all(s[0]==c[0] for s,c in zip(stages,checks))
    bits = ''.join(unpack(int(s[-1])) for s in stages[:n])
    expected = ''.join(f'{b:08b}' for b in bytes.fromhex(arm[-1]))
    assert bits.startswith(expected)
    if arm[2]:
        assert reason=='marker' and arm[3]==len(expected)
        assert bits[len(expected):].startswith(f'{0x4b65a5b2:032b}')
    else:
        assert bits==expected and reason!='marker'
    if reason=='disagree':
        assert float(checks[-1][1])<.25 and stages[-1][-5]!=stages[-1][-1]
    errors = [(int(s[-1])^pack(truth,j)).bit_count()
              for j,s in enumerate(stages) if 10*(j+1)<=len(truth)]
    print(k,reason,n,pending,len(checks)-1,checks[-1],errors,flush=True)


def report(d):
    build(d,instrument)
    order,source,_,group = GROUPS[0]
    seed,size = group[0]
    for level in (-5,8):
        t = [seed,level,*design('aarch64')[source-4800000][2:]]
        with TemporaryDirectory() as tmp:
            wave = Path(tmp)/'wave'
            digest,base,_ = run(t,order,wave)
            actual,row,log = run(t,order,wave,exe=d/'probe')
        assert digest==actual and base==row and len(row[1])==size*2
        print(level,score(row),flush=True)
        for k,arm in enumerate(row[2]):
            audit(log,k,arm,row[1])


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
