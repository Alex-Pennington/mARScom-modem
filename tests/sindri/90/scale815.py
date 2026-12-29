"""Compare 150S prefix demapping and a diagnostic final-file SNR substitution."""
from collections import defaultdict
from pathlib import Path
import sys

from center813 import CASES, snap, inspect as baseline
from trace784 import edit, trace


def emit(key,expr):
    return trace(key,expr).replace('T784 ','T663 paths ')


def prepare(root):
    src = root/'third_party/m110-modem'
    edit(src/'src/modem/m110a_codec.h',[
        ('size_t coded_per_block = 0;',emit('file_soft','soft_bits')),
        ('viterbi.decode_block(soft_for_viterbi, decoded_bits, true);',
         emit('file_in','soft_for_viterbi')+emit('file_bits','decoded_bits'))])
    edit(src/'api/modem_rx.cpp',[
        ('#include "api/modem_rx.h"', '\nstatic float file815;\n'),
        ('snr_db = codec.estimate_snr_from_probes(syms);',
         '\nfile815=snr_db;'+emit('file_db','std::vector<int>{int(1000000*snr_db)}')),
        ('opts = DecodeOptions::snr_weighted(snr_db);',
         emit('stream_db','std::vector<int>{int(1000000*snr_db)}')),
        ('S.codec->demap_frames(E, f0, f1, S.phase_offset, opts, soft);','''
        if (S.blocks_fed==7) {
            std::vector<soft_bit_t> alt815;
            S.codec->demap_frames(E,f0,f1,S.phase_offset,
                                   DecodeOptions::snr_weighted(file815),alt815);
            auto combo815=S.codec->block_viterbi_input(alt815);
        '''+emit('alt_soft','alt815')+emit('alt_in','combo815')+'}'),
        ('const auto v = S.codec->block_viterbi_input(soft);',
         emit('stream_soft','soft')+emit('stream_in','v'))])


def inspect(row,data,lines):
    tag = 'T663 paths '
    b = baseline(row,data,[l for l in lines if not l.startswith(tag)])
    fields = defaultdict(list)
    for line in lines:
        if line.startswith(tag):
            key,*values = line[len(tag):].split()
            fields[key].append(list(map(int,values)))
    b[7]['paths815'] = dict(fields)
    b[7]['outputs815'] = {k:row[k][0]['hex'] for k in ('whole','stream')}
    return b


if __name__=='__main__':
    snap.study.run(*(Path(x).resolve() for x in sys.argv[1:]),cases=CASES,
                   configure=snap.prior.configure,trace=snap.TRACE,inspect=inspect,
                   channel=snap.channel,prepare=prepare)
