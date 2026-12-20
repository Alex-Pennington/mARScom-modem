# SPDX-License-Identifier: GPL-3.0-or-later
"""Progress file of one run_line.py row (`--progress PATH`).

A thread rewrites PATH atomically (temp file, rename) every `interval` seconds, and at once when the stage changes, with the
stage the row is in, the seconds it has run, the bits the streaming scorer has compared so far and
the bits it expects in all. Only the scoring stage counts bits, so before it the figure is 0 of the
expected total; `stage` and `stage_s` say where the row is. The reader (batch.py) turns those into
a percentage from measured stage shares.
"""
import json
import os
import threading
import time
from pathlib import Path


class Progress:
    def __init__(self, path, interval=10.0, stage_fn=None, peak_fn=None):
        self.path, self.interval = Path(path), interval
        self.stage_fn = stage_fn or (lambda: "start")
        self.peak_fn = peak_fn or (lambda: None)
        self.bits_total, self.bits_scored = None, 0
        self.t0 = time.monotonic()
        self._stage, self._stage_t0 = None, self.t0
        self._stop = threading.Event()
        self._t = threading.Thread(target=self._loop, daemon=True)

    def start(self):
        self.write()
        self._t.start()
        return self

    def set_total(self, bits):
        self.bits_total = int(bits)

    def scored(self, bits):
        """Called by the scorer after each piece with the bits compared so far."""
        self.bits_scored = int(bits)

    def write(self, final=False):
        stage = "done" if final else self.stage_fn()
        now = time.monotonic()
        if stage != self._stage:
            self._stage, self._stage_t0 = stage, now
        doc = {"pid": os.getpid(), "stage": stage, "elapsed_s": round(now - self.t0, 1),
               "stage_s": round(now - self._stage_t0, 1), "bits_scored": self.bits_scored,
               "bits_total": self.bits_total, "peak_rss_mb": self.peak_fn(),
               "updated_unix": round(time.time(), 1)}
        tmp = self.path.with_name(self.path.name + f".{os.getpid()}.tmp")
        try:
            tmp.write_text(json.dumps(doc))
            os.replace(tmp, self.path)
        except OSError:
            pass

    def _loop(self):
        last = time.monotonic()
        while not self._stop.wait(min(1.0, self.interval)):
            if self.stage_fn() != self._stage or time.monotonic() - last >= self.interval:
                last = time.monotonic()
                self.write()

    def stop(self, final=True):
        self._stop.set()
        if self._t.is_alive():
            self._t.join()
        self.write(final=final)
