#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Stored-vector self-check of the runner's numerics: run it on a board before trusting its records.

  python3 -I conformance/selfcheck.py

Checks, against sha256 digests made once with scipy 1.11 (scipy.signal.resample_poly, hilbert) on
x86-64: the PCG64 byte stream the test data comes from; the resampler at every ratio the runner uses
(the 8 and 9.6 kHz and 48 and 96 kHz conversions); the serial receiver's 96 kHz IQ stream, against the digest of this machine's architecture (the
resampler, the FFT Hilbert step and the 10 kHz rotation, three 20 s pieces). Prints PASS or FAIL for
each, then one summary line with the numpy version, machine and numpy's active SIMD features. Exit 0
when every check passes, 1 otherwise (a failed check, or any error). Takes no arguments, reads
nothing, writes nothing (no bytecode either), and starts no process.

The IQ digest is stored per architecture (x86_64, aarch64) because numpy's FFT is not bit-identical
across them. A FAIL on the IQ check with the resampler checks passing points at numpy's FFT (numpy
before 2.0, or a build whose floating-point contraction differs); a FAIL on the resampler checks points at the
filter design or at numpy's elementwise arithmetic. Neither is a decoding result: the records'
received-bit digests and error counts are the invariant, these digests are not (conformance/cluster.md).
"""
import hashlib
import platform
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

PCG_SEED7_BYTES_100000 = "091ec126c71e71a35b91e5ef27791f2d022f0d76747c332453bb3f76e0aa4c7c"
# resample_poly(float64(int16 from PCG64(7).bytes(6002)), up, down)
RESAMPLE = {
    (5, 1): "e2e86b2686c667a1a0cf3238de8489a7100e369a2c8256fc539310be7044d748",
    (1, 5): "05e49f054ebb43b7d19d2f498e3e039ac2e96d19a4ccb7f26b30c7fd52607f72",
    (5, 6): "73f25093d612c7d2055ca8cee58cf3b921e22d1892b8a135fee78d2de0cc46f8",
    (6, 5): "96e061ae9f06c3f08da5676e2748c91a50e577127900438aadb1e20038e16c9b",
    (1, 6): "4f9290721bf3567b694e159d18f98ef5961d6c91161942be1e0e75984058ec8d",
    (12, 1): "48e49a839feb2d327946c51ca37f18777b5f6c25b96082b68d652b34d114616f",
    (2, 1): "7fa3b116c658fc6de139d30dc0b6c0cde510cba95a4b189c4b3d3e3598c3a06d",
    (10, 1): "b30f1f78c2b792feb0bdbc636a50fa547cdb56a5b395a1ea2e96bf6b31389dd7",
}
# b"".join(iq_pieces(int16 PCG64(4).bytes(2 * 9600 * 45) // 4 at 9600 Hz)), by platform.machine().
# The resampler output that feeds the FFT is identical on both (checked: same sha256 on x86-64 and
# under qemu-aarch64); numpy's FFT then rounds differently (pocketfft compiled with fused
# multiply-add on aarch64): about 99 percent of the FFT output values differ in the last bit or two,
# so the IQ stream (float32) differs in some values. The decoded bits do not (cluster.md).
IQ_SERIAL = {
    # scipy 1.11 on x86-64, matched by numpy 2.1 to 2.5 on x86-64 with every SIMD dispatch tried
    "x86_64": "965cf268b0912ee19a8f812bdb9c12251872f05c856f7447a15162e11b5f26c1",
    # DERIVED UNDER qemu-aarch64 (Debian python 3.13.5, numpy 2.1.3 cp313 manylinux aarch64). Not yet
    # confirmed on physical hardware: the cluster's first receipt from a board confirms or replaces it.
    "aarch64": "68c4793fcca6d190855b8cd6d4f0169248fa3cfb5d64464bf4e9925fc54fb68a",
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def samples(seed, n):
    import numpy as np
    return np.frombuffer(np.random.Generator(np.random.PCG64(seed)).bytes(2 * n), dtype="<i2").copy()


class Mem:
    """An in-memory mono 16-bit signal with the three members iq_pieces reads."""

    def __init__(self, x, fs):
        self.x, self.fs, self.n = x, fs, len(x)

    def read(self, lo, hi):
        return self.x[lo:min(hi, self.n)]


def checks(R):
    import numpy as np
    yield "pcg64-bytes", sha(np.random.Generator(np.random.PCG64(7)).bytes(100000)), PCG_SEED7_BYTES_100000
    x = samples(7, 3001).astype(np.float64)
    for (up, down), want in RESAMPLE.items():
        yield f"resample {up}/{down}", sha(R.resample_poly(x, up, down).tobytes()), want
    iq = Mem((samples(4, 9600 * 45) // 4).astype(np.int16), 9600)
    machine = platform.machine().lower()
    machine = {"amd64": "x86_64", "arm64": "aarch64"}.get(machine, machine)
    yield f"serial-iq ({machine})", sha(b"".join(R.iq_pieces(iq))), IQ_SERIAL.get(machine, f"no stored digest for {machine}")


def main():
    ok = True
    try:
        import runner_lib as R
        for name, got, want in checks(R):
            if got == want:
                print(f"PASS {name}")
            else:
                ok = False
                print(f"FAIL {name}: got {got} want {want}")
        import numpy as np
        try:
            from numpy._core._multiarray_umath import __cpu_features__ as feats
        except ImportError:
            try:
                from numpy.core._multiarray_umath import __cpu_features__ as feats
            except ImportError:
                feats = {}
        simd = ",".join(k for k, v in feats.items() if v and k.startswith(("AVX", "FMA", "ASIMD", "NEON", "SVE", "SSE4")))
        info = f"numpy={np.__version__} machine={platform.machine()} python={platform.python_version()} simd={simd or '-'}"
    except Exception as e:                      # any failure to run is a failed check
        print(f"FAIL selfcheck could not run: {type(e).__name__}: {e}")
        ok, info = False, "numpy=?"
    print(f"selfcheck {'OK' if ok else 'FAILED'} {info}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
