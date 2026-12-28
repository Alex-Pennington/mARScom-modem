"""Read-only 150L sign trace. Use only the saved 642 file inputs."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

from adverse629 import patch, digest
from grid630 import DUMP
from inversion642 import require

TAGS = ('target_-2', 'target_-1.75', 'g1_-2', 'g1_-1.75', 'g2_-2', 'g2_-1.75')


def instrument(source, out):
    s = out/'tree'
    shutil.copytree(source, s)
    flags = ['g++', '-std=c++17', '-O2', '-pthread', '-I'+str(s), '-I'+str(s/'src')]
    dump = DUMP.replace('2880', '34560')
    tx = s/'api/modem_tx.cpp'
    t = patch(tx.read_text(), '#include <mutex>', '#include <mutex>\n#include <fstream>\n#include <cstdlib>')
    t = patch(t, 'class ModemTXImpl {', dump+'\nclass ModemTXImpl {')
    anchor = '        stream.insert(stream.end(), symbols_with_probes.begin(), symbols_with_probes.end());'
    tx.write_text(patch(t, anchor, '        vec630("tx",symbols_with_probes);\n'+anchor))
    subprocess.run(flags+[str(tx), str(s/'test/tx/modem_tx_wav.cpp'), '-o', str(out/'tx')], check=True)

    h = s/'src/modem/m110a_codec.h'
    t = '#include <cstdio>\n#include <fstream>\n#include <cstdlib>\n'+h.read_text()
    anchor = '        return (fours_count > zeros_count) ? 4 : 0;'
    t = patch(t, anchor, r'''
        std::fprintf(stderr, "VOTES %d %d\n", zeros_count, fours_count);
'''+anchor)
    anchor = '        return decode_soft_bits(soft_bits, block_mismatches);'
    t = patch(t, anchor, r'''
        if (config_.bps==150 && std::getenv("SINDRI_630_STAGE")) {
            static thread_local bool once = false;
            if (!once) {
                once = true;
                std::string prefix(std::getenv("SINDRI_630_STAGE"));
                std::fprintf(stderr, "OFFSET %d %d %d\n", phase_offset, unknown_len, known_len);
                // Independent codec copies. Never feed replay to judge().
                for (int off: {0,4}) {
                    auto shadow = *this;
                    std::vector<soft_bit_t> demapped;
                    shadow.demap_frames(all_symbols, 0, all_symbols.size()/pattern_len, off, opts, demapped);
                    if (off == phase_offset && demapped != soft_bits) std::abort();
                    auto bytes = shadow.decode_soft_bits(demapped, nullptr);
                    std::ofstream(prefix+".bytes"+std::to_string(off),std::ios::binary)
                        .write(reinterpret_cast<const char*>(bytes.data()),bytes.size());
                }
            }
        }
'''+anchor)
    anchor = '            viterbi.decode_block(soft_for_viterbi, decoded_bits, true);'
    t = patch(t, anchor, r'''
            if (config_.bps==150 && std::getenv("SINDRI_630_STAGE")) {
                static thread_local int counter = 0;
                std::ofstream(std::string(std::getenv("SINDRI_630_STAGE"))+".soft"+std::to_string(counter++),
                              std::ios::binary).write(reinterpret_cast<const char*>(soft_for_viterbi.data()),
                                                     soft_for_viterbi.size());
            }
'''+anchor)
    h.write_text(t)

    rx = s/'api/modem_rx.cpp'
    t = patch(rx.read_text(), 'class ModemRXImpl {', dump+'\nclass ModemRXImpl {')
    anchor = '        std::vector<uint8_t> decoded = run_codec(equalized_symbols);'
    rx.write_text(patch(t, anchor, r'''
        vec630("raw",brain_result.data_symbols);
        vec630("phase",phase_corrected);
        vec630("eq",equalized_symbols);
        std::fprintf(stderr, "ALIGN %zu %d %ld %.9g %.9g\n",cut,brain_result.start_sample,
           long(decoder.data_start(brain_result)),brain_result.phase_offset,brain_result.phase_rate);
'''+anchor+r'''
        std::ofstream(std::string(std::getenv("SINDRI_630_STAGE"))+".native",std::ios::binary)
          .write(reinterpret_cast<const char*>(decoded.data()),decoded.size());
'''))
    test = s/'test/rx/stream_vs_whole.cpp'
    t = test.read_text().split('    // streaming\n')[0]
    test.write_text(t+r'''
    std::ofstream(dump+".whole.bin",std::ios::binary)
        .write(reinterpret_cast<const char*>(w.data.data()),w.data.size());
    std::fprintf(stderr,"END %d %d %d %.17g %.17g %d %d %d %d %d\n",int(w.mode),w.eom_sequence,
        w.success,w.quality_db,w.block_quality_min_db,w.d1,w.d2,w.acq_multipath,w.acq_later_frame,w.countdown);
    return 0;
}
''')
    subprocess.run(flags+[str(rx), str(test), '-o', str(out/'rx')], check=True)


def capture(out, previous):
    records = {r['tag']: r for name in ('records', 'corrected')
               for r in map(json.loads, (previous/(name+'.jsonl')).read_text().splitlines())}
    for tag in TAGS:
        item = records[tag]
        d = previous/tag
        target = out/tag
        target.mkdir()
        env = dict(os.environ, SINDRI_630_STAGE=str(target/'v'))
        require(digest((d/'test.wav').read_bytes()) == item['rendered'], 'waveform')
        subprocess.run([str(out/'tx'), '--mode', '150L', '--lead', '0.5', '--tail', '1.0',
                        str(d/'payload'), str(target/'tx.wav')], env=env, capture_output=True, check=True)
        require(digest((target/'tx.wav').read_bytes()) == item['clean'], 'clean')
        with (target/'log').open('w') as log:
            subprocess.run([str(out/'rx'), '--dump', str(target/'v'), str(d/'test.wav')],
                           env=env, stdout=log, stderr=log, timeout=150, check=True)
        lines = (target/'log').read_text().splitlines()
        off = int(next(l for l in lines if l.startswith('OFFSET ')).split()[1])
        require(off in (0, 4), 'offset')
        for a, b in [('native', 'bytes'+str(off)), ('soft2', 'soft'+str(off//4))]:
            require((target/('v.'+a)).read_bytes() == (target/('v.'+b)).read_bytes(), a)
        require((target/'v.whole.bin').read_bytes() == (d/'rx.whole.bin').read_bytes(), 'output')
        report = next(l for l in item['trace']['native'] if 'L629RESULT' in l)
        fields = dict(x.split('=') for x in report.split('L629RESULT ')[1].split())
        keys = 'mode seq success q min d1 d2 acq later countdown'.split()
        end, = [l for l in lines if l.startswith('END ')]
        require(end.split()[1:] == [fields[k] for k in keys], 'native fields')
        print(tag, [l for l in lines if l.startswith(('ALIGN ', 'VOTES ', 'OFFSET ', 'END '))], flush=True)


if __name__ == '__main__':
    source, previous, out = (Path(x).resolve() for x in sys.argv[1:])
    out.mkdir(parents=True, exist_ok=False)
    instrument(source, out)
    capture(out, previous)
