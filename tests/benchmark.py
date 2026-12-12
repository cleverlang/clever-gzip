"""Measure allocation and decoding and check every output outside the timer."""
from pathlib import Path
import gzip
import os
import statistics
import subprocess
import sys
import tempfile

exe = Path(sys.argv[1]).resolve()
data = b"".join(f"{i:07d},GET,/items/{i % 10003:05d},200,application/json\n".encode("ascii")
                for i in range(1_000_000))
blob = gzip.compress(data, compresslevel=6, mtime=0)
with tempfile.TemporaryDirectory() as directory:
    base = Path(directory).resolve()
    src = base / "input.gz"
    out = base / "out.bin"
    src.write_bytes(blob)

    def run():
        return subprocess.run([exe, src.name], cwd=base, env=dict(os.environ, CLEVER_ROOT=str(base)),
                              capture_output=True, timeout=60)

    times = []
    for trial in range(12):
        result = run()
        result.check_returncode()
        if out.read_bytes() != data:
            raise RuntimeError("incorrect output")
        out.unlink()
        if trial:
            times.append(int(result.stdout.split()[-1]))
    crc = bytearray(blob)
    crc[-8] ^= 1
    src.write_bytes(crc)
    result = run()
    if result.returncode != 2 or out.exists():
        raise RuntimeError("corrupted CRC accepted")
    print("input", len(blob), "output", len(data), "milliseconds", times,
          "median", statistics.median(times))
