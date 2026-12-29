"""Collect ranks after the frozen #98 choice, without changing its result or verifier."""
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

PIN = 'b26738a6eb4221243ec120df104de6264bdc0fcce530ae9b0fba25d6e494c8af'
TRACE = '''
    ranked = sorted(range(1920), key=lambda j: (abs(soft[j]), j))
    print(arm, 'clean', clean, 'errors', bad, 'chosen test', test,
          'flipped', selected != raw, 'first three', ranked[:3],
          'rank and magnitude', [(j,ranked.index(j)+1,round(abs(soft[j]),5))
                                for j in (1187,1276)], flush=True)
'''


def run(root):
    text = (root/'task.py').read_text()
    anchor = '    return dict(pcm=digest(pcm)'
    if sha256(text.encode()).hexdigest() != PIN or text.count(anchor) != 1:
        raise ValueError('task revision')
    with TemporaryDirectory() as tmp:
        work = Path(tmp)
        trace = work/'trace.py'
        trace.write_text(text.replace('root = Path(__file__).resolve().parent',
                                      'root = Path('+repr(str(root))+')')
                         .replace(anchor, TRACE + anchor))
        args = ['--task-id','fresh/20','--seed','7700121','--attempt-dir',work]
        subprocess.run([sys.executable,'-I',trace,*args,'--work-dir',work],
                       timeout=120, check=True)
        subprocess.run([sys.executable,'-I',root/'verify.py',*args,'--exit','0'],
                       timeout=90, check=True)


if __name__ == '__main__':
    run(Path(sys.argv[1]).resolve())
