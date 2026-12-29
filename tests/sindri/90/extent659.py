"""I16 300L. Two #90 diagnostic IDs and two disjoint same-length controls."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from hold655 import pinned_sources
from shift656 import PIN, OBSERVE, replace_once
from survey654 import SIDES, classify, require, sha256, verified
from terminal657 import release

BUILD = '148de365bf91c86ca90a61921af9ff0489b3d1f793d6460f3e113f172a2e4d89'
CASES = [('clean/300L/1',7000051,120), ('noise/300L/2',7000055,120),
         ('clean/300L/hold659',6590101,180), ('noise/300L/hold659',6590102,180)]
LABELS = ('full','short','legacy','none-late')

# Copies only. Probe whether a marker already exists before extent truncation.
TRACES = [
    ('        result.acq_multipath = brain_result.multipath;', r"""
        std::fprintf(stderr, "T659 file %ld %ld\n", long(brain_result.start_sample),
                     long(decoder.data_start(brain_result)));
"""),
    ('        const size_t blocks_seen = bf > 0 ? (phase_corrected.size()', r"""
        std::fprintf(stderr, "T659 initial %zu %ld\n", phase_corrected.size()/pattern, eom_bit);
"""),
    ('        S.grid = std::make_unique<BrainDecoder::DataGrid>', r"""
        std::fprintf(stderr,"T659 stream %ld %ld\n",long(S.cut)+long(S.br.start_sample),
                     long(S.cut)+long(S.dec->data_start(S.br)));
"""),
    ('        if (whole * S.p < esym) {', r"""
        {
            auto bits659 = S.bits;
            auto v659 = S.vit;
            if (!S.codec->uncoded())
                for (uint8_t bit : v659.flush_decoder()) bits659.push_back(bit);
            auto b659 = M110ACodec::bits_to_bytes(bits659);
            const auto marker659 = cut_at_eom(b659);
            std::fprintf(stderr,"T659 finish %zu %zu %zu %zu %ld %ld\n",
                nframes_in, esym/S.p, S.blocks_fed, bits659.size(), long(S.eom_bit), long(marker659));
        }
"""),
    ('        result.eom_sequence = eom_bit >= 0;\n        result.eom_detected', r"""
        std::fprintf(stderr,"T659 judge %d %d %d %d %zu %zu %zu %zu %ld %d\n",
            int(result.acq_multipath),result.acq_later_frame,int(result.countdown),
            block_frames,sig,whole,blocks_seen,decoded.size(),eom_bit,int(mmse));
"""),
]
FIELDS = dict(file='start data', stream='start data', initial='frames marker',
              finish='frames equalized fed bits scanned shadow',
              judge='multipath later countdown bf sig whole seen bytes marker mmse')


def build(repo, job, root, *, prepare=None):
    src = root/'src'
    src.mkdir()
    raw = subprocess.check_output(['git','-C',repo,'archive',PIN,'third_party'])
    subprocess.run(['tar','-x','-C',src],input=raw,check=True)
    for name, pin in [('observe.py',OBSERVE),('build.sh',BUILD)]:
        data = (job/name).read_bytes()
        require(sha256(data).hexdigest() == pin, name)
        (root/name).write_bytes(data)
    build_text = (root/'build.sh').read_text()
    script = build_text[build_text.index('root=$PWD'):build_text.index('cd ../m110b-appc')]
    script = '\n'.join(l for l in script.splitlines() if not l.startswith('compile m110d_'))
    if prepare is not None:
        prepare(src)
    srcfile = src/'third_party/m110-modem/api/modem_rx.cpp'
    code = srcfile.read_text()
    for anchor, trace in TRACES:
        code = replace_once(code,anchor,trace+anchor)
    (srcfile.parent/'extent659.cpp').write_text(code)
    # Apply the same fallback observer to the instrumented translation unit.
    anchor = '    void stream_fallback() {'
    (srcfile.parent/'extent659.cpp').write_text(replace_once(
        code,anchor,anchor+r' std::printf("fallback=1\n");'))
    script += '\ncompile api/extent659.cpp test/rx/observe.cpp -o "$work/trace659"\n'
    subprocess.run(['bash','-eu','-c',script], cwd=src, env=dict(os.environ,work=str(root)),check=True)


# Apply both executables to the very same WAV. Compare native stdout except CPU times,
# and the bytes from both output files. Keep the task's normal verifier input intact.
COMPARE = r"""
    if tool=='stream_vs_whole' and mode=='300L':
        outputs = [Path('out.'+s+'.bin') for s in ('whole','stream')]
        before = [f.read_bytes() for f in outputs]
        for f in outputs:
            f.unlink()
        q = subprocess.run([root/'trace659',*args],capture_output=True,timeout=180)
        def stable(msg):
            return re.sub(rb'cpu_(whole|stream)=\S+',b'',msg)
        assert q.returncode==p.returncode and stable(q.stdout)==stable(p.stdout)
        assert before == [f.read_bytes() for f in outputs]
        lines = [l for l in q.stderr.decode().splitlines() if l.startswith('T659 ')]
        with Path('trace').open('a') as f:
            print(json.dumps(lines),file=f)
"""


def parse(lines):
    paths = {}
    for line in lines:
        _, name, *values = line.split()
        if name in SIDES or name == 'file':
            side = 'whole' if name == 'file' else name
            require(side not in paths, 'reacquisition')
            paths[side] = {}
        fields = dict(zip(FIELDS[name].split(),map(int,values),strict=True))
        require(name not in paths[side], 'duplicate observation')
        paths[side][name] = fields
    require(set(paths) == set(SIDES) and all('judge' in d for d in paths.values()), 'judge coverage')
    return paths


def run(repo, job):
    require(__debug__ and sys.byteorder == 'little', 'platform')
    with TemporaryDirectory() as folder:
        root = Path(folder)
        jobs = pinned_sources(job,root)
        build(repo,job,root)
        for task,seed,size in CASES:
            if size == 180:
                require(task not in jobs and seed not in jobs.values(),'held-out collision')
            else:
                require(jobs[task] == seed, 'seed')
            d = root/str(seed)
            d.mkdir()
            common = (root/'common.py').read_text()
            common += f'\njobs[{task!r}] = {seed}\n'
            common += 'original = arms\ndef arms(a):\n'
            common += f'    for k,b in original(a):\n        if k in {LABELS!r}:\n'
            common += f'            yield k, a.truth[:{size}] if k in ("short","legacy") else b\n'
            (d/'common.py').write_text(common)
            (d/'verify.py').write_bytes((root/'verify.py').read_bytes())
            anchor = '    return p.stdout.decode()'
            (d/'task.py').write_text(replace_once((root/'task.py').read_text(),anchor,COMPARE+anchor))
            subprocess.run([sys.executable,'-IB',d/'task.py','--task-id',task,'--seed',str(seed),
                            '--work-dir',d,'--attempt-dir',d],cwd=root,check=True,timeout=600)
            record,truth = verified(d,task,seed,(d/'result.json').read_bytes())
            require(list(truth)==list(LABELS),'incomplete arms')
            for (label,row),line in zip(record['rows'],(d/'trace').read_text().splitlines(),strict=True):
                trace = parse(json.loads(line))
                for side in SIDES:
                    e, = row[side]
                    trace[side]['result'] = classify(truth[label],e)
                print(json.dumps(dict(task=task,seed=seed,label=label,frames=row['frames'],
                                      stop=row['stop'],blocks=release(row,truth[label]),
                                      equal=row['blocks_equal'],fallback=row['fallback'],**trace)),flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('repo',type=Path)
    parser.add_argument('job',type=Path)
    args = parser.parse_args()
    run(args.repo,args.job)
