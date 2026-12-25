#!/usr/bin/env python3
"""Choose the clean flag's soft-BER limits from appc_sim --records files, by docs/GATE-CALIBRATION.md.

    calib_soft.py choose RECORDS...            limits from tuning data
    calib_soft.py score T3200,T4800,T6400,T8000,T9600 RECORDS...   the flag with those limits

The other conditions of the flag stay as in src/appc_rx.h. Erasures are not in the records, so the
flag computed here is never stricter than the receiver's for that reason. `differs` counts records where the flag computed here with the present limits is not the receiver's own."""
import json, re, sys

RATES = ["3200", "4800", "6400", "8000", "9600"]
MIN_SNR = dict(zip(RATES, [10.5, 16.0, 17.0, 23.5, 23.5]))
OLD = dict(zip(RATES, [0.0005, 0.001, 0.00015, 0.0005, 0.00015]))
GRID = [float(f"{m}e{e}") for e in (-5, -4, -3) for m in (1, 1.5, 2, 3, 4, 5, 6, 8)] + [0.01]


def load(paths):
    by = {r: [] for r in RATES}
    seen = set()
    for p in paths:
        for line in open(p):
            if not line.startswith('{"rec"'):
                continue
            r = json.loads(line)
            key = (r["mode"], r["channel"], r["snr"], r["seed"])
            if key in seen:
                sys.exit(f"trial twice: {key}")
            seen.add(key)
            by[re.match(r"\d+", r["mode"]).group()].append(r)
    return by


def passes(r, rate, limit):
    return bool(r["eom"] and r["blocks"] and r["min_snr"] >= MIN_SNR[rate] and 0 <= r["max_raw"] <= 0.06
                and r["probe_err"] <= 0.10 * r["probes"] and r["max_soft"] <= limit)


def count(rs, rate, limit):
    hit = [r for r in rs if passes(r, rate, limit)]
    good = sum(r["exact"] for r in hit)
    return good, len(hit) - good


def choose(by):
    print("| bit/s | records | exact | present limit: clean exact, wrong | largest limit with 0 wrong | chosen | clean exact, wrong | differs |")
    print("|---|---|---|---|---|---|---|---|")
    out = []
    for rate in RATES:
        rs, best = by[rate], None
        for t in GRID:
            if count(rs, rate, t)[1]:
                break
            best = t
        if best is None:
            sys.exit(f"{rate}: wrong passes at the smallest limit; the soft BER cannot separate them")
        new = best / 2 if best < OLD[rate] else max(best / 2, OLD[rate])
        out.append(new)
        o, n = count(rs, rate, OLD[rate]), count(rs, rate, new)
        diff = sum(passes(r, rate, OLD[rate]) != bool(r["clean"]) for r in rs)
        print(f"| {rate} | {len(rs)} | {sum(r['exact'] for r in rs)} | {OLD[rate]:g}: {o[0]}, {o[1]} | "
              f"{best:g} | {new:g} | {n[0]}, {n[1]} | {diff} |")
    print("\nlimits", ",".join(f"{t:g}" for t in out))


def score(by, limits):
    print("| bit/s | records | exact | present: clean exact, wrong | new limit | new: clean exact, wrong |")
    print("|---|---|---|---|---|---|")
    for rate, t in zip(RATES, limits):
        rs = by[rate]
        o, n = count(rs, rate, OLD[rate]), count(rs, rate, t)
        print(f"| {rate} | {len(rs)} | {sum(r['exact'] for r in rs)} | {o[0]}, {o[1]} | {t:g} | {n[0]}, {n[1]} |")
        for r in rs:
            if passes(r, rate, t) and not r["exact"]:
                print("wrong pass:", json.dumps(r), file=sys.stderr)


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "choose":
        choose(load(sys.argv[2:]))
    elif len(sys.argv) > 3 and sys.argv[1] == "score":
        lim = [float(x) for x in sys.argv[2].split(",")]
        if len(lim) != 5:
            sys.exit("five limits, 3200 to 9600")
        score(load(sys.argv[3:]), lim)
    else:
        sys.exit(__doc__)
