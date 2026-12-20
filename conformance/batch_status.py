#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Full-screen status of a conformance batch for a plain Linux text console (80x25 or larger).

  batch_status.py STATE [--interval 5] [--once] [--ascii]

Reads STATE/status.json every 5 s and redraws: an overall bar with percent and ETA (UTC), one bar
per running row, the counts, the last finished rows, the modem commit and the last submit. ANSI
escapes and box-drawing characters only, standard library only. A missing, partial or stale file
shows a message; the display never exits on bad input. Ctrl-C leaves it.
"""
import argparse
import json
import os
import shutil
import sys
import time

ASCII = {"h": "-", "v": "|", "tl": "+", "tr": "+", "bl": "+", "br": "+", "ml": "+", "mr": "+", "full": "#", "empty": "."}
BOX = {"h": "─", "v": "│", "tl": "┌", "tr": "┐", "bl": "└", "br": "┘", "ml": "├", "mr": "┤", "full": "█", "empty": "░"}
BOLD, RESET, DIM, RED, GREEN, YELLOW, REV = "\x1b[1m", "\x1b[0m", "\x1b[2m", "\x1b[31m", "\x1b[32m", "\x1b[33m", "\x1b[7m"


def load(path):
    try:
        with open(path) as f:
            d = json.load(f)
        return d if isinstance(d, dict) else None
    except (OSError, ValueError):
        return None


def num(x, default=0.0):
    try:
        return float(x)
    except (TypeError, ValueError):
        return default


def bar(pct, width, ch):
    pct = max(0.0, min(100.0, num(pct)))
    n = int(round(width * pct / 100.0))
    return ch["full"] * n + ch["empty"] * (width - n)


def hm(seconds):
    s = int(max(0, num(seconds)))
    return f"{s // 3600}h{(s % 3600) // 60:02d}m" if s >= 3600 else f"{s // 60}m{s % 60:02d}s"


def short_utc(t, long=False):
    """'2026-12-23T14:05:00Z' -> '12-23 14:05Z' (or the full stamp when long)."""
    if not isinstance(t, str) or len(t) < 16:
        return "-"
    return t if long else f"{t[5:10]} {t[11:16]}Z"


def fit(text, w):
    text = str(text)
    return text[:w].ljust(w)


def render(s, st_path_age, width=80, height=25, ch=BOX, color=True):
    """Return the screen as a list of lines (each exactly `width` columns, escapes aside)."""
    c = (lambda code, t: f"{code}{t}{RESET}") if color else (lambda code, t: t)
    inner = width - 4
    lines = []

    def box(text="", raw=None):
        body = raw if raw is not None else fit(text, inner)
        lines.append(f"{ch['v']} {body} {ch['v']}")

    def rule(title=""):
        t = f" {title} " if title else ""
        lines.append(ch["ml"] + ch["h"] + t + ch["h"] * (width - 3 - len(t)) + ch["mr"])

    lines.append(ch["tl"] + ch["h"] * (width - 2) + ch["tr"])
    if s is None:
        box("mARScom conformance batch")
        box("")
        box("waiting for status.json ... (is `batch.py run` started? is the state directory right?)")
        while len(lines) < height - 1:
            box("")
        lines.append(ch["bl"] + ch["h"] * (width - 2) + ch["br"])
        return lines
    counts = s.get("counts") or {}
    sig = s.get("signal_s") or {}
    eta = s.get("eta") or {}
    lanes = s.get("lanes") or {}
    phase = str(s.get("phase", "?")).upper()
    stale = st_path_age is not None and st_path_age > 30
    box(f"mARScom 110 conformance batch  modem {str(s.get('modem_commit', '?'))[:12]}  "
        f"runner {str(s.get('runner_commit', '?'))[:8]}" + (" TEST" if s.get("short_run") is not None else ""))
    state_txt = f"{phase}" + (f"  (STALE: no update for {int(st_path_age)} s: is the batch running?)" if stale else "")
    box(f"State {state_txt}   CPUs {lanes.get('cpus_used', '?')}/{lanes.get('cpus', '?')}   "
        f"mem {num(lanes.get('mem_predicted_mb')) / 1024:.1f}/{num(lanes.get('mem_budget_mb')) / 1024:.1f} GB   "
        f"updated {short_utc(s.get('updated'))}")
    rule("OVERALL")
    pct = num(s.get("pct"))
    etxt = f"ETA {short_utc(eta.get('utc'))}  ({hm(eta.get('seconds'))} left)" if eta.get("utc") else "ETA -"
    bw = max(10, inner - len(f" {pct:5.1f}%  {etxt}") - 2)
    box(f"[{bar(pct, bw, ch)}] {pct:5.1f}%  {etxt}")
    box(f"Rows done {counts.get('done', 0)}/{counts.get('runnable', 0)}   passed {counts.get('passed', 0)}   "
        f"failed {counts.get('failed', 0)}   gap {counts.get('gap', 0)}   remaining {counts.get('remaining', 0)}   "
        f"running {counts.get('running', 0)}")
    box(f"Signal {hm(sig.get('done'))}/{hm(sig.get('total'))}   run errors "
        f"{counts.get('error', 0)}   interrupted attempts {counts.get('interrupted_attempts', 0)}   "
        f"ETA basis: {eta.get('basis', '-')}")
    room = height - 1 - len(lines) - 5 - 3          # rule+rows of recent (>=2), submit rule+2
    nrun = max(1, min(6, room - 1 - 2))
    rule("RUNNING")
    run = [r for r in (s.get("running") or []) if isinstance(r, dict)]
    rec = [r for r in (s.get("recent") or []) if isinstance(r, dict)]
    idw = min(33, max([len(str(r.get("row_id", ""))) for r in run + rec] + [12]))
    bw = max(6, inner - idw - 1 - 7 - 1 - 14)
    for r in run[:nrun]:
        box(f"{fit(r.get('row_id', '?'), idw)} {bar(r.get('pct'), bw, ch)} {num(r.get('pct')):5.1f}% "
            f"ETA {short_utc(r.get('eta_utc'))}")
    if len(run) > nrun:
        box(f"... and {len(run) - nrun} more running")
    if not run:
        box("(no row running)")
    rule("LAST FINISHED")
    nrec = max(2, height - 1 - len(lines) - 4)
    for r in rec[:nrec]:
        res = (r.get("result") or r.get("outcome") or "?").upper()
        col = GREEN if res == "PASS" else (RED if res in ("FAIL", "ERROR") else YELLOW)
        txt = f"{fit(r.get('row_id', '?'), idw)} {res:<12} {short_utc(r.get('end'))}  {hm(r.get('wall_s'))}"
        box(raw=c(col, fit(txt, inner)))
    if not rec:
        box("(none yet)")
    rule("SUBMIT")
    sub = s.get("submit") or {}
    if sub:
        box(f"Last submit {short_utc(sub.get('last_attempt'), True)}: {str(sub.get('result', '?')).upper()}"
            f"{'  (queued, will retry)' if sub.get('queued') else ''}   rows {sub.get('rows', '-')}")
        box(f"{sub.get('detail', '')}")
    else:
        box("no submit yet")
        box("")
    while len(lines) < height - 1:
        box("")
    lines.append(ch["bl"] + ch["h"] * (width - 2) + ch["br"])
    return lines


def frame(path, ascii_only=False):
    sz = shutil.get_terminal_size((80, 25))
    width, height = max(80, min(sz.columns, 120)), max(25, sz.lines)
    s = load(path)
    if s is not None:                    # the submitter keeps running (and is run by hand) after status.json is written
        sub = load(os.path.join(os.path.dirname(path), "submit_status.json"))
        if sub:
            s["submit"] = sub
    age = None
    if s is not None:
        try:
            age = time.time() - os.path.getmtime(path)
        except OSError:
            age = None
    try:
        return render(s, age, width, height, ASCII if ascii_only else BOX), width, height
    except Exception as e:                         # a malformed field must not end the display
        lines = render(None, None, width, height, ASCII if ascii_only else BOX)
        lines[3] = f"{BOX['v'] if not ascii_only else '|'} " + fit(f"status.json is not readable as a status ({type(e).__name__})", width - 4) + \
            f" {BOX['v'] if not ascii_only else '|'}"
        return lines, width, height


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("state")
    p.add_argument("--interval", type=float, default=5.0)
    p.add_argument("--once", action="store_true", help="print one frame without escapes and exit")
    p.add_argument("--ascii", action="store_true", help="plain + - | # . instead of box-drawing characters")
    a = p.parse_args(argv)
    path = os.path.join(a.state, "status.json")
    if a.once:
        lines, _, _ = frame(path, a.ascii)
        print("\n".join(lines))
        return 0
    out = sys.stdout
    out.write("\x1b[?25l\x1b[2J")
    try:
        while True:
            lines, width, height = frame(path, a.ascii)
            out.write("\x1b[H" + "\x1b[K\n".join(lines) + "\x1b[K\x1b[J")
            out.flush()
            time.sleep(max(0.5, a.interval))
    except KeyboardInterrupt:
        pass
    finally:
        out.write("\x1b[?25h\x1b[0m\n")
        out.flush()
    return 0


if __name__ == "__main__":
    sys.exit(main())
