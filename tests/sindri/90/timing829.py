"""Existing 807 patch, new matched timing and false-rejection contrasts."""
from pathlib import Path
import sys

import stream807
import probe824
import hold826

CASES = probe824.CASES+hold826.CASES+[
    (task,8120101) for task,_ in probe824.CASES if '812early-' in task]


if __name__=='__main__':
    stream807.channel = probe824.base.channel
    stream807.run(*(Path(x).resolve() for x in sys.argv[1:]),cases=CASES)
