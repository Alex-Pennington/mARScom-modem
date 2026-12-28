"""I16 attribution on four 659 cuts. No changes to receiver decisions."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

import extent659 as study
from extent659 import CASES, pinned_sources, replace_once, require

PROBE = r"""
    template<class T>
    static void dump660(const char* path, const std::vector<T>& v, size_t n, bool append=false) {
        auto f = std::fopen(path, append ? "ab" : "wb");
        if (!f || n > v.size() || std::fwrite(v.data(), sizeof(T), n, f)!=n || std::fclose(f))
            std::abort();
    }

    static void matrix660(const char* side, ModeId id, const std::vector<complex_t>& E,
                          size_t n, int phase, const RxConfig& cfg) {
        M110ACodec probe(id);
        size_t p = probe.config().unknown_data_len + probe.config().known_data_len;
        if (!cfg.use_snr_weighted_demapper || !cfg.estimate_snr_from_probes ||
            n < 576 || E.size() < n*p || phase != probe.probe_phase_offset(E)) std::abort();
        dump660((std::string(side)+".eq").c_str(),E,576*p);
        auto weight = [&](size_t end) {
            return probe.estimate_snr_from_probes(std::vector<complex_t>(E.begin(),E.begin()+end*p));
        };
        std::fprintf(stderr,"T660 %s %zu %d %.9g %.9g %.9g\n", side,n,phase,
                     weight(288),weight(576),weight(n));
        // Keep weight windows fixed when shortening the file symbol vector.
        for (size_t frames = 576; ; frames = n) {
            for (int schedule : {0,1,2,3}) {
                M110ACodec c(id);
                std::vector<soft_bit_t> soft;
                for (size_t start=0; start<frames; start+=288) {
                    size_t end = std::min(frames,start+288);
                    size_t window = schedule==0 ? n : schedule==1 ? 576 :
                                    schedule==2 ? end : 288;
                    c.demap_frames(E,start,end,phase,DecodeOptions::snr_weighted(weight(window)),soft);
                }
                std::vector<soft_bit_t> first(soft.begin(),soft.begin()+c.block_size());
                if (c.select_zero_interleave(first)) std::abort();
                auto name = std::string(side)+std::to_string(frames)+"."+std::to_string(schedule);
                dump660((name+".soft").c_str(),soft,2*c.block_size());
                auto bytes = c.decode_soft_bits(soft);
                dump660(name.c_str(),bytes,244);
            }
            if (frames == n) break;
        }
    }

"""

EXTRA = [
    ('    void stream_feed_block(size_t f0, size_t f1) {',PROBE),
    ('        std::vector<uint8_t> decoded = run_codec(equalized_symbols);', r"""
        std::fprintf(stderr,"T660 onset %ld %ld\n",long(cut)+long(brain_result.start_sample),
                     long(cut)+long(decoder.data_start(brain_result)));
        matrix660("F",mode_id,equalized_symbols,equalized_symbols.size()/
                  (mode_cfg.unknown_data_len+mode_cfg.known_data_len),
                  codec.probe_phase_offset(equalized_symbols),config_);
"""),
    ('        if (S.blocks_fed == 0 && soft.size() == static_cast<size_t>(S.codec->block_size()) &&', r"""
        dump660("native.soft",soft,soft.size(),f0!=0);
        if (f1==576) matrix660("S",S.mode_id,E,f1,S.phase_offset,S.cfg);
"""),
    ('        mode_cfg.interleaver = codec.config().interleaver;',r"""
        dump660("native.F",decoded,244);
"""),
    ('        S.blocks_fed++;\n        // The EOM',r"""
        if (S.blocks_fed==1) {
            auto bytes = M110ACodec::bits_to_bytes(S.bits);
            dump660("native.S",bytes,244);
        }
"""),
]

TAIL = """
fs,x = transmit(a.truth,False)
base = fs,channel(x,fs)
row = capture('none-late',a.truth)
assert row['stop']==611724 and not row['fallback']
"""


def distance(x,y):
    return sum((a^b).bit_count() for a,b in zip(x,y,strict=True))


def measure(d,seed):
    def data(name):
        return (d/name).read_bytes()
    truth = data('in')
    require(len(truth)==240,'truth length')
    evidence = {'seed':seed}
    for line in data('meta').decode().splitlines():
        _,key,*v = line.split()
        require(key not in evidence,'duplicate trace')
        evidence[key] = list(map(float,v))
    require(evidence['onset']==evidence['stream'],'absolute onset')
    require(data('native.soft')==data('S576.2.soft'),'stream soft inputs')
    evidence['same_eq'] = data('F.eq')==data('S.eq')
    evidence['same_soft'] = data('F576.2.soft')==data('S576.2.soft')
    for key in ['F636','F576','S576']:
        variants = [data(key+'.'+str(i)) for i in range(4)]
        if key!='F576':
            side = key[0]
            require(data('native.'+side)==variants[0 if side=='F' else 2],'native parity')
        evidence[key] = []
        for b in variants:
            require(b[:180]==truth[:180] and len(b)==244,'first block')
            bits = ''.join(f'{x:08b}'[::-1] for x in b)
            marker = bytes.fromhex('d2a6a54d')
            word = ''.join(f'{x:08b}'[::-1] for x in marker)
            evidence[key].append([distance(b[:240],truth),distance(b[240:],marker),bits.find(word)])
    return evidence


def run(repo,job):
    require(__debug__ and sys.byteorder=='little','platform')
    with TemporaryDirectory() as folder:
        root = Path(folder)
        jobs = pinned_sources(job,root)
        original = study.TRACES
        try:
            study.TRACES = original + EXTRA
            study.build(repo,job,root)
        finally:
            study.TRACES = original
        task_text = (root/'task.py').read_text().split('# Per-task positive witness')[0]+TAIL
        anchor = '    return p.stdout.decode()'
        meta = r"""
        Path('meta').write_text('\n'.join(l for l in q.stderr.decode().splitlines()
            if l.startswith(('T660 ','T659 stream '))))
"""
        for task,seed,size in CASES:
            require(jobs.get(task)==seed if size==120 else
                    task not in jobs and seed not in jobs.values(),'seed')
            d = root/str(seed)
            d.mkdir()
            (d/'common.py').write_text((root/'common.py').read_text()+f'\njobs[{task!r}]={seed}\n')
            (d/'task.py').write_text(replace_once(task_text,anchor,study.COMPARE+meta+anchor))
            subprocess.run([sys.executable,'-IB',d/'task.py','--task-id',task,'--seed',str(seed),
                            '--work-dir',d,'--attempt-dir',d],cwd=root,check=True,timeout=300)
            print(json.dumps(measure(d,seed)),flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('repo',type=Path)
    parser.add_argument('job',type=Path)
    args = parser.parse_args()
    run(args.repo,args.job)
