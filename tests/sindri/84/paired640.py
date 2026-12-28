"""Offline HF scorer controls and aggregate checks. No worker or receipt access."""
import hashlib
import math
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import ModuleType

PINS = {
    3: "f4d815db37cbb6d3cf689157a5a1ea8b9891e72373e84cf5604865ea3bf191a0",
    4: "540e6d35f8ab15cbc6730131759acc4fb99b3fc7a1e0b7d0fc1c4227696deadc",
}


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def controls(phase, source):
    code = source.read_bytes()
    check(hashlib.sha256(code).hexdigest() == PINS[phase], "unexpected verifier")
    v = ModuleType("reviewed_verifier")
    exec(compile(code, str(source), "exec"), v.__dict__)
    seed = 640000 + phase
    good = v.payload("4800S", seed)
    one = bytes([good[0] ^ 1]) + good[1:]
    two = bytes([good[0] ^ 3]) + good[1:]

    def score(stock, candidate=None, retry=0, selected=0, path="file",
              mode="4800S", ok=1, end=1, candidate_end=None):
        lines = [f"4800S\tfade\t{seed}\t372960\t1"]
        for lane in v.PATHS:
            for policy in v.POLICIES:
                active = lane == path and policy == "guarded"
                data = candidate if active and candidate is not None else stock
                stop = candidate_end if active and candidate_end is not None else end
                blocks, first = (0, -1) if lane == "file" else (1, 480)
                reduced = int(policy == "probe" or (active and retry))
                fields = [lane, policy, mode, ok, stop, blocks, first, 0, 1, 1, 1, 1, reduced]
                if phase == 4:
                    fields.extend([retry if active else 0, selected if active else 0, 0, 0, 0])
                lines.append("\t".join(map(str, fields + [data.hex()])))
        with TemporaryDirectory() as directory:
            Path(directory, "result.tsv").write_text("\n".join(lines) + "\n", encoding="ascii")
            return v.assess("4800S", "fade", seed, directory)

    for data, flags, expected in [
        (good, {}, (0, 1, 1, 0)), (good, {"ok": 0}, (0, 1, 0, 0)),
        (one, {}, (1, 0, 0, 1)), (good[:-1], {}, (8, 0, 0, 1)),
        (good + b"x", {}, (0, 0, 0, 1)), (good, {"end": 0}, (0, 0, 0, 1)),
        (good, {"mode": "2400L"}, (0, 0, 0, 1)),
    ]:
        for row in score(data, **flags).values():
            check(tuple(row[k] for k in ("errors", "exact", "delivered", "false_delivery"))
                  == expected, "delivery classification")
    print(f"phase {phase}: 7 classification controls x 6 rows passed")
    if phase == 3:
        return
    for before, after, errors, false in [
        (one, good, 0, 0), (two, one, 1, 1), (one, two, 2, 1),
        (one[:-1], good[:-1], 8, 1), (one + b"x", good + b"x", 0, 1)
    ]:
        row = score(before, after, 1, 1)["file", "guarded"]
        check((row["errors"], row["false_delivery"]) == (errors, false), "selection")
    score(one, one, 1, 0)
    for kwargs, why in [
        ({"selected": 0}, "stock fallback mismatch"),
        ({"candidate_end": 0}, "unsafe selection"),
        ({"candidate": good[:-1]}, "unsafe selection"),
        ({"ok": 0}, "unsafe selection"),
        ({"mode": "2400L"}, "scope"), ({"path": "stream"}, "scope"),
    ]:
        try:
            score(one, **({"candidate": good, "retry": 1, "selected": 1} | kwargs))
        except ValueError as exc:
            check(str(exc) == why, str(exc))
        else:
            raise ValueError(f"expected {why}")
    print("phase 4: 5 selected, 1 unchanged rollback, 6 invalid controls passed")


def bounds(label, stock, guarded, delta, half, better):
    # Nonnegative error savings from reported zero regressions. No case IDs.
    n, bits = 32, 14400
    a, b = (round(float(x) * n * bits) for x in (stock, guarded))
    for value, printed in [(a, stock), (b, guarded)]:
        check(f"{value / (n * bits):.6f}" == printed, "BER rounding")
    saved = a - b
    check(f"{-saved / (n * bits):.7f}" == delta, "mean")
    squares = [q for q in range(saved % 2, saved**2 + 1, 2)
               if q * n >= saved**2 and
               f"{2.0395 * math.sqrt((q - saved**2/n)/(n-1)/n) / bits:.7f}" == half]
    # Store attainable moments and maximum only, never per-case estimates.
    states = {(0, 0, 0)}
    for _ in range(better):
        states = {(s+x, q+x*x, max(m, x)) for s, q, m in states
                  for x in range(1, saved-s+1) if q+x*x <= max(squares)}
    maxima = [m for s, q, m in states if s == saved and q in squares]
    check(bool(maxima), "infeasible moments")
    print(label, a, b, "saved", saved, "sum of squares", squares,
          "largest saving range", min(maxima), max(maxima))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("paired640.py PHASE3_VERIFY_PY PHASE4_VERIFY_PY")
    for number, filename in enumerate(sys.argv[1:], 3):
        controls(number, Path(filename))
    bounds("fade", "0.001172", "0.001100", "-0.0000716", "0.0000746", 7)
    bounds("stress", "0.007899", "0.007849", "-0.0000499", "0.0000498", 5)
