"""Control for the WAV writer's per-message RMS normalization. Temporary TX only."""
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from prefix662 import run, require
from shift656 import PIN, replace_once


def fixed(repo,job,bundle):
    with TemporaryDirectory() as folder:
        d = Path(folder)
        raw = subprocess.check_output(['git','-C',repo,'archive',PIN,'third_party/m110-modem'])
        subprocess.run(['tar','-x','-C',d],input=raw,check=True)
        src = d/'third_party/m110-modem'
        tx = (src/'test/tx/modem_tx_wav.cpp').read_text()
        tx = replace_once(tx,'static_cast<float>((7000.0 / 32768.0) / rms)','0.30f')
        tx = replace_once(tx,'long s = std::lround', 'if (std::abs(v)>=1) std::abort(); long s = std::lround')
        cc = ['g++','-std=c++17','-O2','-ffp-contract=off','-pthread','-I.','-Isrc','-D_USE_MATH_DEFINES']
        subprocess.run(cc+['-c','api/modem_tx.cpp'],cwd=src,check=True)
        for name in ('modem_tx_wav','noend'):
            code = tx if name=='modem_tx_wav' else replace_once(tx,'cfg.mode = m->second;',
                                                              'cfg.mode = m->second; cfg.include_eom = false;')
            (src/'test/tx/fixed.cpp').write_text(code)
            subprocess.run(cc+['test/tx/fixed.cpp','modem_tx.o','-o',d/name],cwd=src,check=True)
        require((bundle/'stream_vs_whole').is_file(),'missing receiver')
        (d/'stream_vs_whole').symlink_to(bundle/'stream_vs_whole')
        run(job,d)


if __name__=='__main__':
    fixed(*(Path(p).resolve() for p in sys.argv[1:]))
