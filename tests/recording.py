# SPDX-License-Identifier: GPL-3.0-or-later
"""Loads a recorded output of a real program from tests/recordings/ for a parser test.

A recording is the program's own output, written by tests/recordings/make_recordings.py on a host that
has the build. It starts with a header of '# key: value' lines, ended by '# ---': program, commit (the
commit of the binary, read from the build's stamp), binaries (SHA-256 of each program used), date (UTC, when it was recorded) and command. Nothing in the
body is added or edited by hand. A recording that is absent, or whose header lacks those three, is not
used. An absent recording skips the test with the reason; a header that is malformed, names another
program, has a '-dirty' commit or lacks a date fails it.
"""
import re
import unittest
from pathlib import Path

DIR = Path(__file__).resolve().parent / "recordings"


def load(name, program, required=False):
    """(header dict, body bytes) of tests/recordings/NAME. Absent: unittest.SkipTest, or AssertionError when
    required (a test CI must run)."""
    path = DIR / name
    if not path.is_file():
        if required:
            raise AssertionError(f"recording {name} is missing: CI runs make_recordings.py before the tests")
        raise unittest.SkipTest(f"recording {name} not generated yet: run tests/recordings/make_recordings.py "
                                f"on a host with the build")
    raw = path.read_bytes()
    head, sep, body = raw.partition(b"# ---\n")
    if not sep:
        raise AssertionError(f"{name}: no '# ---' line ending the provenance header")
    header = {}
    for line in head.decode().splitlines():
        m = re.fullmatch(r"# ([a-z_]+): (.+)", line)
        if not m:
            raise AssertionError(f"{name}: header line {line!r} is not '# key: value'")
        header[m.group(1)] = m.group(2)
    if header.get("program") != program:
        raise AssertionError(f"{name}: recorded from {header.get('program')!r}, not {program!r}")
    if not re.fullmatch(r"[0-9a-f]{40}", header.get("commit", "")):
        raise AssertionError(f"{name}: header has no clean 40-hex commit (a '-dirty' tree is rejected: record from a clean checkout)")
    if not re.fullmatch(r"(\w+=[0-9a-f]{64} ?)+", header.get("binaries", "")):
        raise AssertionError(f"{name}: header has no '# binaries:' line of program=sha256 (made by an older "
                             "make_recordings.py: record again)")
    if not re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", header.get("date", "")):
        raise AssertionError(f"{name}: header has no UTC date")
    return header, body
