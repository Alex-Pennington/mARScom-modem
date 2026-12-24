# SPDX-License-Identifier: GPL-3.0-or-later
"""Recreate the 529 test sources without running historical panels.
Use a new private work directory and a pinned modem source tree."""
from pathlib import Path
from unittest.mock import patch
import subprocess
import sys
import generate, predictive_panel, order523, lag523, capture524, pair524
import union524, route526, agree526, rescue528, trace529


def defer_compile(args, **kwargs):
    # Only the final instruments need binaries.
    assert args[0] == 'g++' and kwargs.get('check')
    return subprocess.CompletedProcess(args, 0)


def prepare(src):
    with patch.object(subprocess, 'run', defer_compile):
        generate.build(src)
        for module in (predictive_panel, order523, lag523, capture524, pair524):
            module.build()
        union524.build(capture524.root, union524.pre, False)
        union524.build(pair524.trial, union524.post, True)
        for module in (route526, agree526, rescue528, trace529):
            module.build()


def compile_probe(path):
    subprocess.run(['g++', '-std=c++17', '-O2', '-static', '-ffp-contract=off',
                    '-pthread', f'-I{path}', '-DM110D_WALSH_FING_THR=2.0',
                    path/'bench.cpp', '-o', path/'probe'], check=True)


if __name__ == '__main__':
    prepare(Path(sys.argv[1]))
    compile_probe(rescue528.dest)
