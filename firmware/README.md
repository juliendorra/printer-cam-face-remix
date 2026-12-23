# Cadavre Exquis · Vision Print Camera 211646

Experimental RAM app. A power cycle returns to stock. The initial USB
storage launch still needs a compatible backed-up card. Leave it inserted
until power-off. See the launcher README for Mac setup. The thermal printer
can operate on real hardware. The current build still needs a hardware trial.

1. With both people's permission, frame your partner on sensor A. Wait for
   the oval to turn green. Press **SHUTTER**.
2. Wait for the screen to show **B**, wait for green and press **SHUTTER** again.
3. In review **SHUTTER** cycles slices, mosaic and vertical halves.
   **UP/DOWN** step through the overview and three enlargements.
   **BACK** retakes B. Another **BACK** from the B view discards A too.
4. Check for paper, a cool mechanism and a clear exit. Press **PRINT** once
   for all three portraits, even when zoomed. Leave the strip intact.
   During either five-second countdown, BACK cancels the remaining photos.
   The motor and printer supply turn off during these planned breaks.
   If the roller jams, dismiss the alert. Do not retry a jam.
5. **M** changes language. When idle, hold **POWER** for three seconds
   to shut down before disconnecting.

The B view and review each have a 60-second limit. Portraits stay in RAM.
The app clears its working portraits on discard, expiry and after the final portrait or when an alert closes without a retry. There is no album, radio transfer, SD write or flash installer.
This is not a secure RAM wipe. A connected developer host can issue USB
commands, so only use a trusted computer.

## Implementation and tests

The app captures two separate 640 × 480 stills. It averages each 2 × 2
luma block, then calls the same eye-pair search, rotation, scaling and
portrait composition as the web app in `web/exquis.h`. The oval follows the
eye pair after detection. Two consistent frames enable capture. A still
that fails the second eye check leaves you on the same lens. See the
[tracker and model licenses](../web/README.md). The models
occupy separate RAM windows. A 259-entry palette replaces the full RGB565
lookup table and the unused print buffer holds the still during alignment.
Glasses, bangs, lighting or a tilted head may fool it. Zoom and retake
before printing. Aligning the eyes does not guarantee that the mouths meet.

The preview and printer use the same coordinate mapping. The complete square
of each 224 × 224 portrait maps to 384 × 384 dots. Three separate jobs feed
8, 8 and 80 lines after the images. The photo area is 1168 × 384 including
the two small gaps. The final 80 lines are paper advance. Before energizing the
printer, the app renders all three images in the idle still frame buffer
and checks their heat budgets. It then copies one square at a time into the
existing print buffer. Each cycle counts rows instead of using a total print, feed or supply deadline.
The manual watchdog is serviced after each half-row and each blank row.
Individual ADC reads retain their own timeout and iteration bound. The next cycle starts only after a successful job,
a five-second rest with the printer off, and fresh safety checks. The rest
is a design choice based on the upstream printer5 test interval. The factory
firmware does not implement this three-portrait strip. A fault stops the
sequence. A fresh PRINT press is required to resume where supported. Per-line adaptive pulse reduction also
applies to the shorter jobs. The separate bench report variant can hold an unresolved fault for inspection.

## Build from source

Run all commands from this repository's root. Use Python 3.12 with pyelftools, Git, Make, patch, shasum and the AppoTech OpenRISC cross compiler. The native bench also needs Rust. Node runs the browser tests. Use the [pinned upstream toolchain instructions](https://github.com/jonathanperret/vision-print-cam/tree/9dde1701fa7e144fde5254ec4388d080da4fa6c8#getting-started). Set PREFIX to the directory containing bin/or1k-appotech-elf-gcc.

```sh
git clone https://github.com/jonathanperret/vision-print-cam ../vision-print-cam
export VPC="$(cd ../vision-print-cam && pwd)"
git -C "$VPC" checkout 9dde1701fa7e144fde5254ec4388d080da4fa6c8
git -C "$VPC" submodule update --init appotech-sdk apxtool Action_Digital_Kids_Camera_DOOM
git -C "$VPC/appotech-sdk" submodule update --init third_party/tinyusb
# Build the toolchain per upstream if necessary.
export PREFIX="$VPC/appotech-sdk/toolchain/install"
python3 firmware/build_exquis.py "$VPC" "$PREFIX"
python3 firmware/examples.py
python3 firmware/bench.py "$VPC" out/examples/b.raw
bash firmware/check.sh "$VPC" out/examples/a.raw
```

The build exports pinned source trees and the upstream stock fixture into ignored `out/`. The examples script doubles the two bundled grayscale planes for the simulated sensors. To substitute your own consented fixtures use headerless 640 × 480 8-bit luma files. Keep generated outputs private because the bench embeds B and the test captures show both portraits.

The test bench exports pinned vpcemu-rs sources, selects scene B only
on the second emulated sensor, and sets the simulated flash ID to 856015.
It starts the RAM manifest directly. It does not test Mac USB transfer,
stock startup, optics, real sensor orientation, paper or head temperature.
Logs, LCD captures and modelled paper are in `out/exquis-square/check`. The paper
PNG follows the direction of feed. Rotate it 90° anticlockwise to read it.

## Mac launcher

From the repository root, use zsh, a checkout with the pinned apxtool submodule, and a local PyUSB wheel. Packaging verifies the host dependencies, binds the launcher to the manifest and build ID, and runs a file-only dry run. The archive contains the upstream reference ROM used for matching the device. It never writes that ROM. The separate `--apxtool PATH` option accepts an existing checkout of the same revision.

```sh
python3 -m pip download --only-binary=:all: --no-deps PyUSB==1.3.1 -d out
python3 firmware/package_mac.py "$VPC" out/pyusb-1.3.1-py3-none-any.whl out/Cadavre-Exquis-Mac.zip
```

Read the generated README before using the camera. Use only a 211646 and a spare backed-up FAT32 card. Unmount its volumes and keep the cable and card in place until the camera is idle and shut down. The real printer can heat up and move paper. Do not retry a stalled mechanism.

## Interactive emulator

The emulator uses Jonathan Perret's original vpc.wasm and camera image, with the 9dde170 web interface adapted for this build. No cable or launch tool is required.

The two provided portraits follow the firmware's sensor selection. Tap **Use phone cameras** for live images. The S0 and S1 startup events select the rear and selfie camera respectively. The browser releases the old stream before requesting the next lens. The emulated selfie sensor handles reflection. If a browser cannot provide the requested lens, the page pauses and offers another source. Review releases the live track. To use the next pair after a print or timeout, enable the cameras again. On a Mac with one webcam choose the available camera after a missing lens prompt. No network upload of portraits.

Tap the shutter on top twice, waiting for the green oval each time. In review tap the shutter to change modes. PRINT is the bottom right button, M the middle right. The keyboard equivalents are Space, Return and right arrow. The browser shows the emulated paper rotated to landscape and can save the strip. Use Tear off before making a separate strip.

For the current square version, rebuild after building the RAM app. Append `--report` to emulator.py if using the report firmware. Use Jonathan's gh-pages vpc.wasm (9157b18, SHA-256 checked by the bundler). From the repository root run

```sh
git -C "$VPC" fetch origin gh-pages
git -C "$VPC" show 9157b18971857f6090b2dfb982505dfb84f486bb:vpc.wasm > out/vpc.wasm
WASM=out/vpc.wasm
python3 firmware/emulator.py "$VPC" "$WASM" /tmp/Cadavre-Exquis-Emulator.html
node firmware/check_emulator.cjs /tmp/Cadavre-Exquis-Emulator.html
node firmware/check_phone.cjs
```

The first check runs the actual HTML script with the WASM CPU and a minimal DOM in Node. The second uses mocked phone media devices. Neither can establish actual phone access or frame rate.

### One-strip diagnostic variant

The owner verified WebUSB launch of dd74a67e7f71cbf4 on the camera. One physical print ended within portrait three and the app returned to live view. The transient status was not recorded. Do not retry a stalled mechanism. The normal interface returns after both a completed job and most safety stops.

Use `--report` as the last argument to build_exquis.py, check.sh and package_mac.py for an independent Mac RAM kit. Keep the existing two-scene bench in out/exquis/bench. This build goes into out/exquis-report. After an unresolved fault it clears portraits and shows the reason, completed raster lines, feed steps in driver lines, print milliseconds, last line ADC value and driver code. M changes language. POWER for three seconds shuts down. PRINT cannot repeat the job from that screen. Preflight refusals before the driver runs and hardware faults retain their existing handling. ADC is a raw sample, not a temperature. Completed lines and feed are software counts, with no mechanical motion verification.

### Thermal measurements for single-press build 08ce78cec28d0d27

The [211646 stock path](https://github.com/jonathanperret/vision-print-cam/blob/6794f87633f2f5d293760a389e58fc9121cf2080/printer4/NOTES.md#L32-L39) samples the thermistor in the job and at the start of the print loop. [Band 8 begins at ADC 404 or lower](https://github.com/jonathanperret/vision-print-cam/blob/6794f87633f2f5d293760a389e58fc9121cf2080/printer1/NOTES.md#L64-L79). This is a raw count. Neither the [retailer listing](https://www.action.com/fr-fr/p/3222538/appareil-photo-instantane-vision/) nor the upstream notes establish a rated temperature in degrees Celsius for this head. There is no verified sensor calibration. The [upstream thermal test](https://github.com/jonathanperret/vision-print-cam/blob/6794f87633f2f5d293760a389e58fc9121cf2080/printer5/NOTES.md#L104-L111) reports a different physical unit reading 806 at startup and 752 at its minimum during one print.

Our driver checks after each line and can reduce the pulse budget as the head warms. Band 8, ADC failure or an implausible reading aborts the strip. A stop never schedules an automatic restart. The two five-second countdowns are independent of temperature. In a separate instrumented emulator at ADC 812, the complete per-line check averaged 48.85 microseconds over 1,152 lines. The total of 56.28 milliseconds represents 0.282 percent of 19.961 seconds spent printing, excluding the feeds and rests. This measures the executed code in the emulator with the ADC ready model. Physical ADC timing can differ. The trace addresses in check_thermistor.py apply only to that historical binary. Recheck them against the disassembly before profiling any other build.

## Paper after the third portrait

The factory grayscale routine calls the print loop at `0x0204afa8`. A no-paper return of 8 skips the feed. On the normal path the counter at `0x0204afb8` starts at 40. The two calls at `0x0204afbc` and `0x0204afcc` advance four motor half-steps each via `0x0204a75c`. Both calls are followed by delay argument 120. The loop ends at `0x0204afe0`. These are RAM addresses in the published 211646 stock image, verified by disassembly. The binary path at `0x0204b360` also uses 40 pairs.

That gives **80 blank rows, 320 half-steps**, nominally 10 mm at the emulator's 8 rows/mm. See the [factory model](https://github.com/jonathanperret/vision-print-cam/blob/747caae56264a4fd6f3f5ad4541dba340a2147bc/re/printer/stock_model.py). The supplier has not specified a tear clearance here. Some of that advance lies between the head and the tear bar.

| Part | Heated image rows | Blank feed | Purpose |
| --- | ---: | ---: | --- |
| A | 384 | 8 | gap |
| B | 384 | 8 | gap |
| C | 384 | 80 | tear clearance |

In `guarded_print.h` the last job selects `PST_POST_FEED_LINES`. The two shorter gaps are deliberate. In a two-face emulator run of build `27fc2c6bafa0bb19`, the trace recorded the three feeds above, 24,576 strobes per portrait and 1,248 total paper rows. The third powered interval was 7.552 s. The driver still stops for paper, thermal and electrical faults. No feed is forced after a failed print. A software row count cannot detect roller slip or measure the head-to-blade distance.

To distinguish a hidden image from missing pixels, leave the strip intact until the next normal print. Check whether the missing bottom edge appears on the emerging paper. Never pull the paper while the motor is running. Measure any extra clearance needed before changing the final feed.

## If printing stops

A completed print returns to the viewfinder. The camera only shows an alert when it detects a problem. The first count is for image rows. The second count is for blank paper advance. ADC is the last raw reading from a printed line, not a temperature in degrees. It may be zero if nothing was printed.

* **Curved arrow · Fermer l’alerte / Dismiss alert** abandons the unfinished print and returns to the viewfinder. Closing the alert never moves the paper. M switches languages.
* **Printer key** is available only when an action appears, after a five-second pause. Release the key and press it once. The pause does not guarantee cooling. The driver checks the printer again before it can move or heat.
* **Finir le tirage / Finish print** prints just the remaining rows. Leave the strip in place. A fine seam is possible.
* **Finir l’avance / Finish feed** advances only the remaining blank rows. The print head stays inactive.
* **Réimprimer la photo / Reprint photo** restarts the interrupted image on a replacement roll. Replace the roll before pressing PRINT. **Réessayer / Try again** starts an image that had not yet begun.

One extra attempt is available per image. If no action appears, dismiss the alert. After one minute without a choice the camera discards the pending job. A stopped motor, paper slippage or a weak thermal mark may be invisible to the software.

Counts refer to the current portrait. Finishing portrait one or two continues the strip after the normal rest. Closing the alert also cancels all remaining portraits. The camera clears the pair on exit.

## Returning to the installed updater

The permanent 211646 release built with `--sensor` supports **Change game** on the [WebUSB page](https://pd1000-update.juliendorra.chatgpt.site). At the first viewfinder, connect USB, check the camera and select the running game. Choose **Change game**. When the display shows **PD1000 WEBUSB UPDATE** and **READY**, click **Reconnect camera** and select **JT5295 SDK Debug**. No installation takes place until you send a package and confirm it with the shutter.

Finish or discard an active pair before switching. The release checks for the idle first sensor or its failure screen, idle printer hardware, and an exact SHA-256 match for the resident RC1 updater. It accepts a challenge and game build ID, with no executable input. The original RAM launcher and early SHUTTER recovery remain available.
