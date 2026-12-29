"""I22. Read-only serial block observer in a temporary copy of #90's modem."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

import extent659 as base
from extent659 import pinned_sources, replace_once, require, verified, release, classify
from replay658 import PHASE

# One known failure and two disjoint payload/channel seeds per mode.
CASES = [('clean/300S/0',7000040),('noise/150S/2',7000025)]
for cell,start in [('clean/300S',6630101),('noise/150S',6630201)]:
    CASES.extend((f'{cell}/hold663-{i}',start+i) for i in range(2))

TRACE = r"""
        {
            // Only the decided bits available at creation. No Viterbi flush or future data.
            const size_t width = static_cast<size_t>(S.ib);
            const size_t n = std::min(S.bits.size(), S.fec_input.size()/2);
            auto counts = M110ACodec::fec_block_mismatches(S.fec_input,S.bits,2*width);
            const long disagreements = n >= (b+1)*width ? long(counts.at(b)) : -1L;
            long nonzero = 0;
            for (size_t i=2*b*width; i<std::min(2*(b+1)*width,2*n); ++i)
                nonzero += S.fec_input[i]!=0;
            std::fprintf(stderr,"T663 %zu %zu %zu %d %d %d %d %zu %zu %ld %ld %.9g %.9g %.9g %.9g\n",
                b,from,to,int(S.eof),int(S.mmse),int(scored),int(r.passes),width,n,
                disagreements,nonzero,double(q_span),double(r.quality_threshold_db),
                double(q),double(r.block_quality_threshold_db));
        }
"""
COMPARE = base.COMPARE.replace("mode=='300L'","mode in ('150S','300S')").replace("T659 ","T663 ")


def audit(row,data,lines):
    require(not row['fallback'] and row['blocks_equal'],'stream identity')
    blocks = release(row,data)
    for i,(b,line) in enumerate(zip(blocks,lines,strict=True)):
        tag,*fields = line.split()
        idx,lo,hi,eof,mmse,scored,passed,width,n,errors,nz = map(int,fields[:11])
        span,limit,q,floor = map(float,fields[11:])
        require(tag=='T663' and not mmse and idx==i and (lo,hi)==(b['offset'],b['end'])
                and passed==b['passed'] and (not eof or not b['before_finish']),'record join')
        require(passed==(span>=limit and (not scored or q>=floor)),'gate mismatch')
        raw = bytes.fromhex(row['blocks'][i]['hex'])
        wrong = [8*j+k for j,v in enumerate(raw,lo) for k in range(8) if (v^data[j])>>k&1]
        require(bool(wrong)==b['wrong'],'wrong bit mapping')
        b.update(bits=wrong,span=span-limit,margin=q-floor if scored else None,
                 width=width,decided=n,mismatches=errors,nonzero=nz)
    return blocks


def run(repo,job,*,levels=False,cases=CASES,arms=PHASE,local=False,
        configure=None,trace=TRACE,inspect=audit,extra=(),channel=None,prepare=None):
    require(__debug__ and sys.byteorder=='little','platform')
    with TemporaryDirectory() as folder:
        root = Path(folder)
        jobs = pinned_sources(job,root)
        original = base.TRACES
        try:
            base.TRACES = [('        r.below_quality = !r.passes;\n        r.last = last;',trace), *extra]
            base.build(repo,job,root,prepare=prepare)
        finally:
            base.TRACES = original
        for task,seed in cases:
            if configure is not None:
                arms, local, levels = configure(task,seed)
            if 'hold' in task:
                require(task not in jobs and seed not in jobs.values(),'held-out collision')
            else:
                require(jobs[task]==seed,'survey identity')
            d = root/(str(seed)+'-'+task.split('/')[-1])
            d.mkdir()
            common = (root/'common.py').read_text()
            common += f'\njobs[{task!r}]={seed}\noriginal=arms\ndef arms(a):\n'
            common += f'    return ((k,v) for k,v in original(a) if k in {arms!r})\n'
            (d/'common.py').write_text(common)
            (d/'verify.py').write_bytes((root/'verify.py').read_bytes())
            anchor = '    return p.stdout.decode()'
            source = (root/'task.py').read_text()
            if channel is not None:
                source = channel(source,task)
            if levels:
                sd = int(task.rsplit('-',1)[-1])
                require(sd in (900,9000) and task.startswith('noise/'),'noise arm')
                source = replace_once(source,'rng.gauss(0,900)',f'rng.gauss(0,{sd})')
            if local:
                sd = int(task.rsplit('-',1)[-1])
                require(not levels and sd in (0,14000,20000,26000,32000) and
                        task.startswith('noise/150S/'),'local stress')
                # Preserve preamble and all other blocks. Measure over-range draws.
                source = replace_once(source,
                    "return array.array('h',(clamp(v+rng.gauss(0,900)) for v in x))",
                    f"""assert fs==48000
        y = x[:]
        start = 24000+28800+7*28800
        v = [s+rng.gauss(0,{sd}) for s in y[start:start+28800]]
        assert len(v)==28800
        Path('over').write_text(str(sum(abs(round(x))>32767 for x in v)))
        y[start:start+28800] = array.array('h',map(clamp,v))
        return y""")
            (d/'task.py').write_text(replace_once(source,anchor,COMPARE+anchor))
            subprocess.run([sys.executable,'-IB',d/'task.py','--task-id',task,'--seed',str(seed),
                            '--attempt-dir',d,'--work-dir',d],cwd=root,check=True,timeout=600)
            r,truth = verified(d,task,seed,(d/'result.json').read_bytes())
            require(list(truth)==arms,'arm inventory')
            for (label,row),line in zip(r['rows'],(d/'trace').read_text().splitlines(),strict=True):
                blocks = inspect(row,truth[label],json.loads(line))
                events = {s:classify(truth[label],row[s][0]) for s in ('whole','stream')}
                print(json.dumps(dict(seed=seed,task=task,label=label,blocks=blocks,
                                      pcm=row['pcm'],over=int((d/'over').read_text()) if local else None,**events)),flush=True)


if __name__=='__main__':
    run(*(Path(p).resolve() for p in sys.argv[1:]))
