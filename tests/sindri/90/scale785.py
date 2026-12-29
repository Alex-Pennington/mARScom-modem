"""Counterfactual 300S demapping with noncausal whole-file SNR for one block."""
from pathlib import Path
import sys
import tempfile

import length783
from trace784 import capture, compare, diff, edit, observe, trace, unpack


def instrument(root):
    path=root/'third_party/m110-modem/api/modem_rx.cpp'
    # Use the final file attempt, including any truncated-span retry.
    edit(path,[
        ('#include "api/modem_rx.h"', '\nstatic float file785;\n'),
        ('snr_db = codec.estimate_snr_from_probes(syms);',
         '\nfile785=snr_db;'+trace('scale_file','std::vector<int>{int(1000*snr_db)}')),
        ('opts = DecodeOptions::snr_weighted(snr_db);',
         trace('scale_stream','std::vector<int>{int(1000*snr_db)}')),
        ('S.codec->demap_frames(E, f0, f1, S.phase_offset, opts, soft);','''
        if(S.blocks_fed==10){
            std::vector<soft_bit_t> trial785;
            S.codec->demap_frames(E,f0,f1,S.phase_offset,DecodeOptions::snr_weighted(file785),trial785);
            if(trial785.size()!=720) std::abort();
            auto combined785=S.codec->block_viterbi_input(trial785);
            '''+trace('alt_soft','trial785')+trace('alt_in','combined785')+'}')])
    observe(root)


def inspect(core,truth,pair,h,d):
    compare(core,pair,h,d)
    assert len(d['scale_file'])==len(d['file_in']) in (1,2)
    assert len(d['alt_in'])==len(d['alt_soft'])==1
    assert len(d['scale_stream'])==len(d['stream_in'])
    u=sum(d['stream_in'][:12],[])
    u[3600:3960]=d['alt_in'][0]
    bits=core.decode(u)
    assert len(bits)==2126
    x=d['file_soft'][-1][7200:7920]
    v=d['file_in'][-1][3600:3960]
    ref=unpack(truth)
    errors=[diff(ref,y[:1920])[0] for y in (d['file_pre'][-1],d['stream_pre'][-1],bits)]
    return (len(d['file_in']),d['scale_file'][-1][0],d['scale_stream'][10][0],
            diff(x,d['alt_soft'][0])[0],diff(v,d['alt_in'][0])[0],
            diff(d['file_pre'][-1][:2126],bits)[0],core.marker(bits),
            int(h['stream_ok']),int(h['stream_eom']),*errors)


def run(root,core):
    for seed in (7830101,7830102,7850201,7850202):
        for label,truth,pair,h,d in capture(root,seed,core.signals):
            print(seed,label,*inspect(core,truth,pair,h,d),flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        length783.build(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve(),root)
        instrument(root)
        sys.path.insert(0,tmp)
        import core
        run(root,core)
