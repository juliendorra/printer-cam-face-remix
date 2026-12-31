# Cadavre exquis · Printer Cam Face Remix

Take a portrait with the outward lens, then take a selfie. The camera finds both pairs of eyes and levels the faces. Choose **slices**, **mosaic** or **vertical halves** and print three variations on a single strip.

![The same two example portraits mixed three ways in each of the three modes](web/strips.png)

## Try it on your computer

The [web mixer](web/README.md) includes the compiled module, models and two public-domain example portraits. From the repository root run

```sh
python3 -m http.server 8000 --bind 127.0.0.1 --directory web
```

Open [localhost:8000](http://localhost:8000/). Change modes on the examples or choose **Take two photos**. Wait for the green oval before each capture. For phone camera access, serve the contents of `web/` over HTTPS. Both photos are processed locally. Get both people's consent before photographing, printing or saving.

## Run on a camera

- [Firmware, controls and tests](firmware/README.md) for the Vision Print Camera **211646**. This experimental RAM build returns to the stock system at power-off. A single press of PRINT starts all three photos. The next portrait starts as soon as the printer passes its checks.
- [Interactive emulator](firmware/README.md#interactive-emulator) for the actual firmware with two example sensors or phone cameras. It models the printer and never accesses USB.
- [Mac launcher](firmware/README.md#mac-launcher) for packaging a temporary RAM build. The launcher scripts in `mac/` are templates. Use the generated kit for a hardware test.
- [Development log](DEVLOG.md) covers the tracking, print layout, hardware observations and emulator checks.

## Source and credits

The phone mixer and camera share [alignment and composition](web/exquis.h) and [tracking](web/tracker.h). The camera builds on [Jonathan Perret’s Vision Print Camera](https://github.com/jonathanperret/vision-print-cam) and the AppoTech SDK. Their sources, reference camera data and toolchain are external build inputs. The project requires no Pocket Dimensional checkout. Some build filenames and USB protocol identifiers retain the PD1000 name for compatibility.

See the [model licenses](web/licenses.txt) and [sample image credits](web/README.md). The firmware build uses the upstream printer5 driver with [local changes](firmware/continuous.patch). See the [upstream license](firmware/UPSTREAM-LICENSE) and [SDK license](firmware/SDK-LICENSE) for the respective third-party code.

## License

The original code and documentation are available under the [MIT License](LICENSE), copyright © 2026 Julien Dorra.

**All camera dumps are excluded**, including factory firmware, BootROM, flash and memory dumps, even when only part of a dump is included. This project grants no rights to those materials. Third-party code and assets remain subject to their own licenses and notices.

## Shared 211646 build

The game pins [printer-cam-lib](https://github.com/juliendorra/printer-cam-lib) as a Git submodule. Start from a clean checkout with the upstream camera and OpenRISC toolchain available. Run these commands at the repository root.

```sh
git submodule update --init lib/printer-cam
python3 firmware/build_exquis.py "$VPC" "$PREFIX" --sensor
```

Install `out/sensor/duo.pd2` through the [WebUSB catalogue](https://pd1000-update.juliendorra.chatgpt.site/). Hold POWER for 1.5 seconds and release to shut down while idle. Releasing early cancels. The separate RC1 updater still takes 3 seconds.
