"""Expand the two bundled 320x240 public-domain planes into bench fixtures."""
from pathlib import Path

root = Path(__file__).resolve().parents[1]
pair = (root / "web/pair.bin").read_bytes()
size = 320 * 240
if len(pair) != size * 2:
    raise ValueError("Expected two 320 x 240 luma planes")
out = root / "out/examples"
out.mkdir(parents=True, exist_ok=True)
for i, name in enumerate(("a.raw", "b.raw")):
    with (out / name).open("wb") as stream:
        for start in range(size * i, size * (i + 1), 320):
            row = pair[start:start+320]
            stream.write(bytes(value for pixel in row for value in (pixel, pixel)) * 2)
