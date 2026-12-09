"""Export the existing FIPS lookup values from the unchanged Verilog RTL."""

from pathlib import Path
import re
import sys


def table(path):
    function = path.read_text(encoding="utf-8").split("endfunction", 1)[0]
    entries = {int(key, 16): value for key, value in
               re.findall(r"8'h([0-9a-f]{2}):\s*out\s*=\s*8'h([0-9a-f]{2})", function)}
    if len(entries) != 256:
        raise ValueError(f"Expected 256 entries in {path}")
    return [entries[i] for i in range(256)]


repo = Path(__file__).resolve().parents[1]
forward = table(repo / "hdl/aes128_nist.v")
inverse = table(repo / "hdl/aes128_decrypt.v")
Path(sys.argv[1]).write_text("".join(f"{a} {b}\n" for a, b in zip(forward, inverse, strict=True)), encoding="ascii")
