"""Second challenge only. Fresh payloads and fixed block-7 noise windows."""
from pathlib import Path
import sys

from release663 import run

CASES = [(f'noise/150S/hold664b-{sd}',seed)
         for seed in (6640301,6640302) for sd in (0,14000,20000,26000,32000)]


if __name__=='__main__':
    repo,job = map(Path,sys.argv[1:])
    run(repo.resolve(),job.resolve(),cases=CASES,arms=['full'],local=True)
