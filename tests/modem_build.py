# SPDX-License-Identifier: GPL-3.0-or-later
"""The real modem programs, and the recordings made from them, for the tests that need them.

A test file calls ensure() in its setup and gets back a Build: the build directory, the path of each program
it asked for, and the recordings directory. Nothing is skipped for want of a build.

  CONF_BUILD not set   the programs are built from this checkout into the fixed directory build/modem-test
                       (cmake, incremental), under a file lock so parallel test files build once, and the
                       build is stamped: the commit, whether tracked files had changes, and the SHA-256 of
                       every program (BUILD_STAMP). Each call builds again; cmake rebuilds only what changed.
  CONF_BUILD set       that build is used as it is, never rebuilt, but its BUILD_STAMP must exist, name this
                       checkout's HEAD, and match the hash of each program asked for. Missing or mismatched: failure.
  a program's own variable (LIVE_110A_MODEM, LIVE_110A_TXWAV, GALE_M110D_TX, GALE_M110D_RX, GALE_APPC_TX,
                       GALE_APPC_RX) names that program and is taken as given; it is not built or checked.

recordings=True also runs tests/recordings/make_recordings.py from that build (once for a given stamp).
A build that fails, a missing program, a missing or mismatched stamp, or failed recordings raise BuildError
(an AssertionError): a failure, never a skip.

  python3 -I tests/modem_build.py ensure [--record] [PROGRAM ...]   build or check; print the build directory
  python3 -I tests/modem_build.py stamp BUILD_DIR                   stamp a build made elsewhere (CI)

JOBS sets the build parallelism (4).
"""
import argparse
import contextlib
import fcntl
import hashlib
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODEM_SRC = ROOT / "third_party" / "m110-modem"
DEFAULT_BUILD = ROOT / "build" / "modem-test"
RECORDINGS = ROOT / "tests" / "recordings"

# program -> (cmake project, path under the build directory)
PROGRAMS = {
    "m110a_rx": ("bM", "bM/bin/m110a_rx"), "m110a_tx": ("bM", "bM/bin/m110a_tx"),
    "modem_tx_wav": ("bM", "bM/bin/modem_tx_wav"), "m110d_tx": ("bM", "bM/bin/m110d_tx"),
    "m110d_rx": ("bM", "bM/bin/m110d_rx"), "m110_lan": ("bM", "bM/bin/m110_lan"),
    "hfchansim": ("bM", "bM/bin/hfchansim"),
    "appc_tx": ("dsp", "dsp/appc_tx"), "appc_rx": ("dsp", "dsp/appc_rx"),
}
# the variable that names a program, when the caller wants its own
PROGRAM_ENV = {"m110_lan": "LIVE_110A_MODEM", "modem_tx_wav": "LIVE_110A_TXWAV", "m110d_tx": "GALE_M110D_TX",
               "m110d_rx": "GALE_M110D_RX", "appc_tx": "GALE_APPC_TX", "appc_rx": "GALE_APPC_RX"}
# the programs in BUILD_STAMP, when present (m110d_chan is built by the conformance runner itself)
STAMPED = ["bM/bin/modem_tx_wav", "bM/bin/m110a_rx", "bM/bin/m110a_tx", "bM/bin/m110d_tx", "bM/bin/m110d_rx",
           "bM/bin/m110_lan", "bM/bin/hfchansim", "dsp/appc_tx", "dsp/appc_rx", "conformance/m110d_chan"]


class BuildError(AssertionError):
    """The build, its stamp or its recordings are not what the tests need. A failure, never a skip."""


class Build:
    def __init__(self, path, programs):
        self.path = Path(path)
        self.programs = dict(programs)          # name -> Path
        self.recordings = RECORDINGS

    def program(self, name):
        return self.programs[name]

    def export(self):
        """Name each program to the code that reads its variable, unless the caller already set it."""
        for name, path in self.programs.items():
            if name in PROGRAM_ENV:
                os.environ.setdefault(PROGRAM_ENV[name], str(path))
        return self


def head():
    return subprocess.run(["git", "-C", str(ROOT), "rev-parse", "HEAD"], check=True, capture_output=True,
                          text=True).stdout.strip()


def write_stamp(build):
    """BUILD_DIR/BUILD_STAMP: this checkout's commit, whether its tracked files had changes, and the SHA-256 of
    each program present. The programs carry no version of their own: the stamp names the commit."""
    build = Path(build).resolve()
    dirty = subprocess.run(["git", "-C", str(ROOT), "status", "--porcelain", "--untracked-files=no"], check=True,
                           capture_output=True, text=True).stdout.strip() != ""
    lines = [f"commit {head()}", f"dirty {'yes' if dirty else 'no'}"]
    for rel in STAMPED:
        if (build / rel).is_file():
            lines.append(f"{hashlib.sha256((build / rel).read_bytes()).hexdigest()}  {rel}")
    tmp = build / f"BUILD_STAMP.tmp.{os.getpid()}"
    tmp.write_text("\n".join(lines) + "\n")
    os.replace(tmp, build / "BUILD_STAMP")


def read_stamp(build):
    """The build's stamp as {commit, dirty, sums}. BuildError when it is missing or names another commit than
    this checkout's HEAD."""
    path = Path(build) / "BUILD_STAMP"
    if not path.is_file():
        raise BuildError(f"{path} is missing: run `python3 -I tests/modem_build.py stamp {build}` right after the build")
    commit, dirty, sums = None, None, {}
    for line in path.read_text().splitlines():
        key, _, rest = line.partition(" ")
        if key == "commit":
            commit = rest
        elif key == "dirty":
            dirty = rest == "yes"
        elif len(key) == 64:
            sums[rest.strip()] = key
    if commit != head():
        raise BuildError(f"{path}: the build was made at {commit}, this checkout is {head()}: rebuild")
    return {"commit": commit, "dirty": dirty, "sums": sums}


def check_programs(build, rels):
    """Each program exists, is executable, and matches the hash the stamp names."""
    st = read_stamp(build)
    for rel in rels:
        p = Path(build) / rel
        if not os.access(p, os.X_OK):
            raise BuildError(f"{p} is missing or not executable")
        got = hashlib.sha256(p.read_bytes()).hexdigest()
        if st["sums"].get(rel) != got:
            raise BuildError(f"{p} is not the program the build stamp names (hash {got[:12]}, stamp "
                             f"{(st['sums'].get(rel) or 'none')[:12]}): rebuild and stamp in one run")


@contextlib.contextmanager
def locked(path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(f, fcntl.LOCK_UN)


def run(cmd, log):
    with open(log, "a") as f:
        f.write("$ " + " ".join(map(str, cmd)) + "\n")
        f.flush()
        try:
            rc = subprocess.run(cmd, stdout=f, stderr=subprocess.STDOUT).returncode
        except OSError as e:
            raise BuildError(f"cannot run {cmd[0]}: {e}")
    if rc != 0:
        tail = "".join(Path(log).read_text().splitlines(True)[-40:])
        raise BuildError(f"{' '.join(map(str, cmd[:2]))} exited {rc} (log {log}):\n{tail}")


def link_reencode_check(build):
    """The 110A check's nested tool sits beside the programs it drives (m110_lan --live check looks there)."""
    link = build / "bM" / "bin" / "reencode_check.py"
    target = MODEM_SRC / "test" / "rx" / "reencode_check.py"
    if (build / "bM" / "bin").is_dir() and not (link.is_symlink() and os.readlink(link) == str(target)):
        link.unlink(missing_ok=True)
        link.symlink_to(target)


def build_programs(build, names):
    """cmake configure and build of the named programs from this checkout, into build (incremental)."""
    jobs = os.environ.get("JOBS") or "4"
    log = build / "build.log"
    for project, src in (("bM", MODEM_SRC), ("dsp", ROOT)):
        targets = [n for n in names if PROGRAMS[n][0] == project]
        if targets:
            run(["cmake", "-S", str(src), "-B", str(build / project), "-DCMAKE_BUILD_TYPE=Release"], log)
            run(["cmake", "--build", str(build / project), "-j", jobs, "--target", *targets], log)
    link_reencode_check(build)


def record(build):
    """Make the recordings from this build, once for a given stamp and make_recordings.py."""
    script = RECORDINGS / "make_recordings.py"
    key = hashlib.sha256((build / "BUILD_STAMP").read_bytes() + script.read_bytes()).hexdigest()
    mark = build / "RECORDED"
    if mark.is_file() and mark.read_text().strip() == key and (RECORDINGS / "m110d_rx_stream.txt").is_file():
        return
    mark.unlink(missing_ok=True)
    r = subprocess.run([sys.executable, "-I", str(script), "--build", str(build)], capture_output=True, text=True)
    if r.returncode != 0:
        raise BuildError(f"make_recordings.py exited {r.returncode}:\n{(r.stdout + r.stderr)[-3000:]}")
    mark.write_text(key + "\n")


def ensure(programs=(), recordings=False):
    """The Build holding the programs (names in PROGRAMS), and the recordings when asked. See the module doc."""
    programs = list(programs)
    for n in programs:
        if n not in PROGRAMS:
            raise BuildError(f"unknown program {n!r}")
    found = {}
    need = []
    for n in programs:
        given = os.environ.get(PROGRAM_ENV.get(n, ""))
        if given:
            if not os.access(given, os.X_OK):
                raise BuildError(f"{PROGRAM_ENV[n]}={given} is not an executable")
            found[n] = Path(given)
        else:
            need.append(n)
    given_build = os.environ.get("CONF_BUILD")
    if not need and not recordings:
        return Build(given_build or DEFAULT_BUILD, found)
    if given_build:
        build = Path(given_build).resolve()
        if not build.is_dir():
            raise BuildError(f"CONF_BUILD={given_build} is not a directory")
        with locked(build / ".modem_build.lock"):
            check_programs(build, [PROGRAMS[n][1] for n in need])
            link_reencode_check(build)
            if recordings:
                record(build)
    else:
        build = DEFAULT_BUILD
        with locked(build.parent / "modem-test.lock"):
            build.mkdir(parents=True, exist_ok=True)
            # the recordings read these programs
            want = list(need)
            if recordings:
                want += [n for n in ("m110d_tx", "m110d_rx", "modem_tx_wav", "m110a_rx") if n not in want]
            build_programs(build, want)
            write_stamp(build)
            check_programs(build, [PROGRAMS[n][1] for n in want])
            if recordings:
                record(build)
    for n in need:
        found[n] = build / PROGRAMS[n][1]
    return Build(build, found)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    e = sub.add_parser("ensure")
    e.add_argument("--record", action="store_true")
    e.add_argument("programs", nargs="*")
    s = sub.add_parser("stamp")
    s.add_argument("build")
    a = ap.parse_args(argv)
    try:
        if a.cmd == "stamp":
            write_stamp(a.build)
            return 0
        b = ensure(a.programs or list(PROGRAMS), recordings=a.record)
    except BuildError as err:
        print(f"modem_build: {err}", file=sys.stderr)
        return 1
    print(b.path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
