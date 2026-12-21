"""Emit the two disputed serial steps as comparable JSON. Run on each host
with python3 -IB tests/serial_stages.py BUILD. Compare stdout with diff.
These impaired controls are diagnostics, never conformance records.
"""
import hashlib
import json
from pathlib import Path
import sys
import tempfile
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "conformance"))
import runner_lib as R


def trace(tools, work, name, offset):
    row = R.load_rows()[name]
    plan = R.plan_row(row)
    data, tx, sig, channel = (work / f for f in ("input.bin", "tx.wav", "sig.wav", "channel.wav"))
    data.write_bytes(b"".join(R.data_chunks(row, 72000, 1)))
    R._run([tools.require("modem_tx_wav"), "--mode", plan["mode"], data, tx]).check_returncode()
    R.convert_wav(tx, sig, 9600)
    spec, *_ = R.channel_spec(row, row["snr_db"] - offset)
    R.run_m110d_chan(tools, spec, 1, sig, channel)
    stream = hashlib.sha256()
    original = R.iq_blocks

    def blocks(path):
        for block in original(path):
            stream.update(block)
            yield block

    with patch.object(R, "iq_blocks", blocks):
        got, _, _ = R.receive(plan, tools, channel, work, data.stat().st_size, {})
    score = R.count_errors_stream(R.data_chunks(row, 72000, 1), got)
    return dict(offset_db=offset, data=R.sha256_file(data), tx=R.sha256_file(tx),
                channel_input=R.sha256_file(sig), channel=R.sha256_file(channel),
                iq=stream.hexdigest(), received=R.sha256_file(got), score=score)


if __name__ == "__main__":
    tools = R.Tools(sys.argv[1])
    results = {}
    for name, offset in (("110A-2400L-2f-2ms-5hz", 20), ("110B-2400L-2f-5ms-1hz", 30)):
        with tempfile.TemporaryDirectory() as tmp:
            results[name] = trace(tools, Path(tmp), name, offset)
    print(json.dumps(results, sort_keys=True, indent=2))
