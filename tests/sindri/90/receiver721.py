"""Scratch C12800US only. Paired receiver deliveries, no stock edits."""
from pathlib import Path
import sys
import soft671 as base
from shift656 import replace_once

SENTINELS = {7120104: '90', 7130103: '65', 7150102: '74', 7190104: 'full'}
FRESH = [7210100+i for i in range(1, 5)]
LABELS = ('full', 'low', 'short', '90', '80', '65', '60', '00')

START = """
      Eq fixed721 = eq_start;
      std::vector<cd> samples721;
"""
STEP = """
        if (frames.empty() && m.rate == Rate::R12800 && fpb == 1) {
          std::vector<cd> v;
          fixed721.regressor(r,k,v);
          cd z = fixed721.output(v);
          samples721.push_back(z);
          cd d = decide(m.rate,z,par);
          fixed721.update(v,z,d,!dd_frozen && std::norm(z-d)<dd_gate2);
          fixed721.w=eq_start.w;
          fixed721.P=eq_start.P;
        }
"""
FIT = """
      if (samples721.size()==256 && !fr.slipped && fr.erased.empty()) {
        std::vector<double> cost(71), next(71);
        std::vector<int> prev(256*71);
        for (int s=0; s<256; ++s) {
          for (int i=0; i<71; ++i) {
            double g=(50+i)/100.;
            cd z=samples721[s];
            double best=1e100;
            for (int j=std::max(i-2,0); j<=std::min(i+2,70); ++j) {
              double dg=(i-j)*.01;
              double v=cost[j]+4*dg*dg;
              if (v<best) { best=v; prev[s*71+i]=j; }
            }
            next[i]=best+std::norm(z-g*decide(m.rate,z/g,-1))+.001*(g-1)*(g-1);
          }
          cost.swap(next);
        }
        int i=int(std::min_element(cost.begin(),cost.end())-cost.begin());
        for (int s=255; s>=0; --s) {
          fr.y[s]=samples721[s]/((50+i)/100.);
          i=prev[s*71+i];
        }
        std::fprintf(stderr,"fit721\\n");
      }
"""


def patch(source, old, new):
    assert old == '    out.bits.resize(llr.size());' and new == old
    for anchor, fragment, before in [
            ('      const Eq eq_start = eq;', START, False),
            ('        eq.update(u, y, dd, rel);', STEP, True),
            ('      frames.push_back(std::move(fr));', FIT, True)]:
        source = replace_once(source, anchor, fragment+anchor if before else anchor+fragment)
    return source


DRIVER = """
fs,x = transmit(a.truth,False)
assert fs==48000 and len(a.truth)==240
source = channel(x,fs)
turn,mid,late = positions(a,len(x))
assert turn==18316
for label in ([sentinels[a.seed]] if a.seed in sentinels else labels):
    data = a.truth[:120] if label=='short' else a.truth
    y = source[:]
    if label=='low':
        y = array.array('h',(clamp(v/4) for v in source))
    elif label.isdigit():
        floor = int(label)/100
        for i in range(2400):
            y[turn+i]=clamp(source[turn+i]*(floor+(1-floor)*abs(math.cos(math.pi*i/2400))))
    base = fs,y
    target = 'appc_rx'
    row = capture(label,data)
    target = 'observer'
    with wave.open('rx.wav','rb') as w:
        pcm = w.readframes(w.getnframes())
    assert sha(pcm)==row['pcm']
    trial = receive(pcm)
    assert row['truth']==sha(data)
    result = dict(seed=a.seed,label=label,pcm=row['pcm'],truth=row['truth'])
    for name,rec in [('stock',row),('trial',trial)]:
        assert rec['whole']==rec['stream']
        e, = rec['whole']
        raw = bytes.fromhex(e.pop('hex'))
        assert len(raw)==e['n']
        result[name] = dict(e,exact=raw==data,digest=sha(raw),
             bad=[8*j+k for j,(u,v) in enumerate(zip(data,raw)) for k in range(8) if (u^v)>>k&1])
    print(json.dumps(result),flush=True)
"""


def run(repo, job):
    base.CASES = [(('clean' if s%2 else 'noise')+'/C12800US/hold'+str(s),s)
                  for s in [*SENTINELS,*FRESH]]
    base.TRACE = ''
    base.COMPARE = """
    if tool=='observer':
        assert p.stderr.splitlines().count(b'fit721')==1
"""
    base.DRIVER = f'\nsentinels={SENTINELS!r}\nlabels={LABELS!r}\n'+DRIVER
    def edit(src, old, new):
        if old == '    out.bits.resize(llr.size());':
            return patch(src, old, new)
        if old == '    return p.stdout.decode()':
            src = replace_once(src, "s = run('appc_rx',", "s = run(target,")
        return replace_once(src, old, new)
    base.replace_once = edit
    base.run(repo, job)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run(*(Path(a).resolve() for a in sys.argv[1:]))
