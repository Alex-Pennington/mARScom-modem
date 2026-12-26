"""Replay paired survivor-ring builds on identical 110A audio buffers."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "third_party/m110-modem/test/rx"))
from stream_compare import awgn_case, ccir_case


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("legacy", type=Path)
    parser.add_argument("ring", type=Path)
    parser.add_argument("work", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    work = args.work.resolve()
    work.mkdir(parents=True, exist_ok=True)
    tools = SimpleNamespace(bin=str(args.legacy.resolve()), work=str(work))
    grid = {
        "75S": -4, "75L": -4, "150S": -2, "150L": -2, "300S": -2, "300L": -2,
        "600S": 0, "600L": 0, "1200S": 5, "1200L": 5, "2400S": 9, "2400L": 9,
        "4800S": 16,
    }
    cases = [
        (awgn_case(tools, mode, snr, 173), chunk)
        for mode, noisy_snr in grid.items()
        for snr, chunk in ((None, 480), (noisy_snr, 1919))
    ]
    cases += [(ccir_case(tools, mode, "poor", 8, 173), 479)
              for mode in ("300S", "600S", "1200S", "2400S")]

    def replay(case):
        (tag, wav, payload), chunk = case
        reports = {}
        for variant, directory in (("legacy", args.legacy), ("ring", args.ring)):
            prefix = work / f"{tag}-{variant}"
            command = [str(directory / "stream_vs_whole"), "--chunk", str(chunk),
                       "--expect", payload, "--dump", str(prefix), wav]
            result = subprocess.run(command, capture_output=True, text=True)
            if result.returncode not in (0, 1):
                raise RuntimeError(f"{command}: {result.stderr}")
            lines = result.stdout.splitlines()
            line, = (value for value in lines if value.startswith("file="))
            blocks = [value for value in lines if value.startswith("  block ")]
            fields = dict(item.split("=", 1) for item in ("whole_ok=" + line.split(" whole_ok=", 1)[1]).split())
            timing = {key: float(fields.pop(key)) for key in ("cpu_whole", "cpu_stream")}
            reports[variant] = dict(fields=fields, timing=timing, blocks=blocks,
                                    status=result.returncode)
        for path in ("whole", "stream"):
            original = (work / f"{tag}-legacy.{path}.bin").read_bytes()
            modified = (work / f"{tag}-ring.{path}.bin").read_bytes()
            if original != modified:
                raise ValueError(f"Payload changed for {tag} {path}")
        match_fields = ("fields", "blocks", "status")
        if any(reports["legacy"][key] != reports["ring"][key] for key in match_fields):
            raise ValueError(f"Receiver report changed for {tag}: {reports}")
        return dict(case=tag, chunk=chunk, audio_sha256=hashlib.sha256(Path(wav).read_bytes()).hexdigest(),
                    **reports)

    with ThreadPoolExecutor(max_workers=2) as pool, args.output.open("w") as out:
        for row in pool.map(replay, cases):
            print(json.dumps(row, separators=(",", ":")), file=out, flush=True)


if __name__ == "__main__":
    main()
