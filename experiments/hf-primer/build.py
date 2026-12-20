"""Build the offline CPython 3.13 AArch64 worker."""
import hashlib
from pathlib import Path
import stat
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

HERE = Path(__file__).resolve().parent
WHEEL = "numpy-2.2.4-cp313-cp313-manylinux_2_17_aarch64.manylinux2014_aarch64.whl"
SHA256 = "6f527d8fdb0286fd2fd97a2a96c6be17ba4232da346931d967a0630050dfd298"


def download(directory):
    requirements = directory / "requirements.txt"
    requirements.write_text(f"numpy==2.2.4 --hash=sha256:{SHA256}\n")
    dest = directory / "download"
    subprocess.run([
        sys.executable, "-I", "-m", "pip", "--isolated", "--no-cache-dir", "--disable-pip-version-check",
        "download", "--only-binary=:all:", "--no-deps", "--require-hashes",
        "--platform", "manylinux2014_aarch64", "--python-version", "3.13",
        "--implementation", "cp", "--abi", "cp313",
        "--dest", dest, "-r", requirements,
    ], check=True)
    wheel = dest / WHEEL
    if list(dest.iterdir()) != [wheel] or not stat.S_ISREG(wheel.lstat().st_mode):
        raise ValueError("Unexpected pip download")
    if hashlib.sha256(wheel.read_bytes()).hexdigest() != SHA256:
        raise ValueError("NumPy wheel hash mismatch")
    return wheel


def build(wheel):
    files = {name: (HERE / name).read_bytes()
             for name in ("trial.py", "verify.py", "expected.json")}
    for entry in wheel.infolist():
        name = entry.filename
        parts = name.removesuffix("/").split("/")
        if (parts[0] not in {"numpy", "numpy.libs", "numpy-2.2.4.dist-info"}
                or "\\" in name or any(p in ("", ".", "..") for p in parts)):
            raise ValueError(f"Unexpected wheel path: {name}")
        if entry.is_dir() and stat.S_ISDIR(entry.external_attr >> 16):
            continue
        target = "pylib/" + name
        if entry.is_dir() or not stat.S_ISREG(entry.external_attr >> 16) or target in files:
            raise ValueError(f"Unexpected wheel entry: {name}")
        if parts[0] == "numpy" and "tests" in parts[1:-1]:
            continue
        files[target] = wheel.read(entry)

    with ZipFile(HERE.parent / "worker.zip", "w") as worker:
        for name in sorted(files):
            info = ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            worker.writestr(info, files[name], compress_type=ZIP_DEFLATED)


if __name__ == "__main__":
    with TemporaryDirectory() as tmp, ZipFile(download(Path(tmp))) as wheel:
        build(wheel)
