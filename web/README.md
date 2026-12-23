# Cadavre exquis

[Emulated paper](strips.png) · [211646 RAM build and controls](../firmware/README.md)

Take two frontal portraits with permission. Start with the camera facing the other person. After A the phone releases that lens and asks for the selfie lens. If a lens is missing you can explicitly opt into using the available camera. B is mirrored. Wait for the oval to turn green before taking each picture. The mixer scales and levels the two faces automatically. Try any mode and save the current strip. The app processes photos locally. Clear both resets to the example. Leaving the page clears the working pair on pagehide. A saved PNG stays on the device.

The shared C tracker searches at seven face sizes on 320 × 240 luma, then searches near the previous face. Five initial estimates per pupil give a median position during tracking. Two consistent frames enable the shutter. A missed detection resets the tracker. On capture the still gets a fresh search with nine estimates per eye. Low confidence or implausible geometry keeps you on the same lens. A fixed-point similarity transform aligns the eyes at (72, 86) and (152, 86) in 224 × 224 portraits. It corrects roll, size and position. Use one frontal face at a time. Glasses, deep shadows, strong rotations and multiple faces can still confuse it. Edge pixels repeat outside the crop. There is no recognition, identity database or use of a network service for alignment.

The detector uses [Pico facefinder](https://github.com/nenadmarkus/pico/blob/master/core/facefinder) (Git blob ce527413e9d9c60f9601f8e20fa9f978ecf40b9c) and [Pigo puploc](https://github.com/esimov/pigo/blob/v1.4.5/cascade/puploc) (Git blob 0447dcf932b97fd3368ad822d92fa081a4651ed7). See [both MIT licenses](licenses.txt). To regenerate the signed, square-root compressed pupil table, run `python3 models.py pack /path/to/puploc`. Both models ship locally.

The 1168 × 384 strip contains three full 384 × 384 square mixes with two 8-dot gaps. No labels or numbers are printed. The common 224 × 224 aligned portraits keep their original field of view. The renderer scales the two sources independently with bilinear interpolation and applies the cuts at the original relative positions. This enlarges the frame without adding source detail.

- Slices swaps the lower face, interleaves four bands, then makes an oblique cut.
- Mosaic alternates A and B at 4 × 4, 8 × 8 and 16 × 16. Tile widths are 96, 48 and 24 printed dots.
- Vertical halves gives A left and B right, then the reverse, then the reflection of the second mix. Each half is exactly 192 printed dots wide.

The browser approximates paper tones. The static proof comes from the emulator with the trailing paper advance cropped away. Actual heat, contrast, orientation and camera performance need testing.

## Development

From this directory run `sh build.sh` with Zig 0.14.1 on PATH or set ZIG to the executable. Run `node test.cjs` to validate the module, lock and loss, mixing modes and mock phone handoff. Run `node poses.cjs` for 90 transformed portraits and two pan/zoom sequences using the two examples. Serve this directory over HTTPS for camera access. The static page uses index.html, mixer.js, exquis.wasm, pair.bin, licenses.txt and strips.png.

The two example portraits are public-domain US government images. A is [Grace Hopper, US Navy](https://github.com/matplotlib/matplotlib/blob/main/lib/matplotlib/mpl-data/sample_data/grace_hopper.jpg). B is [Eileen Collins, NASA](https://github.com/scikit-image/scikit-image/blob/v0.22.0/skimage/data/astronaut.png). The examples imply no endorsement. The crops are 350 × 262 at (85, 85) and 162 × 122 at (146, 52). Resize each to 640 × 480 grayscale for the sensor fixtures. Resize again to 320 × 240 and concatenate the two raw 8-bit planes for pair.bin.
