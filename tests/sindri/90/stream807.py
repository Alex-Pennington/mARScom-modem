"""Whole-stream DFE amplitude challenge on paired localized 150S stress."""
from pathlib import Path
import sys
import subprocess
from tempfile import TemporaryDirectory

from fresh803 import FRESH as OLD
from repeats685 import channel
from extent659 import build, pinned_sources, replace_once, require, verified
import extent659

FRESH = [(f'noise/150S/hold807-{arm}',s)
         for s in range(8070101,8070105) for arm in ('noise','pure')]
ANCHOR = '            if (S.dfe) S.dfe->advance(S.pcv(), S.eof, S.eq);'
GAIN = r"""
            if (S.dfe && S.mcfg.bps==150 && S.bf==36) {
                auto trial = S.pcv();
                for (auto& v:trial) v *= 2.f;
                S.dfe->advance(trial,S.eof,S.eq);
            } else
"""


def run(repo,job,cases=OLD+FRESH,patch=GAIN):
    with TemporaryDirectory() as folder:
        root = Path(folder)
        jobs = pinned_sources(job,root)
        saved = extent659.TRACES
        try:
            extent659.TRACES = [(ANCHOR,patch)]
            build(repo,job,root)
        finally:
            extent659.TRACES = saved
        for task,seed in cases:
            require(task not in jobs and seed not in jobs.values(),'collision')
            for name in ('stock','trial'):
                d = root/(str(seed)+'-'+task.split('/')[-1]+'-'+name)
                d.mkdir()
                common = (root/'common.py').read_text()
                common += f'\njobs[{task!r}]={seed}\noriginal=arms\ndef arms(a):\n'
                common += "    return ((k,v) for k,v in original(a) if k=='full')\n"
                (d/'common.py').write_text(common)
                (d/'verify.py').write_bytes((root/'verify.py').read_bytes())
                source = channel((root/'task.py').read_text(),task)
                if name=='trial':
                    source = replace_once(source,'[root/tool,*args]',
                        "[root/('trace659' if tool=='stream_vs_whole' else tool),*args]")
                (d/'task.py').write_text(source)
                subprocess.run([sys.executable,'-IB',d/'task.py','--task-id',task,
                                '--seed',str(seed),'--attempt-dir',d,'--work-dir',d],
                               cwd=root,check=True,timeout=600)
                raw = (d/'result.json').read_bytes()
                verified(d,task,seed,raw)
                print(raw.decode().replace('\n',''),flush=True)


if __name__=='__main__':
    run(*(Path(x).resolve() for x in sys.argv[1:]))
