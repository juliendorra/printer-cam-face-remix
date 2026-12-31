# Cadavre exquis · development log

## Two lenses, nine compositions

The original experiment used two guided shots and a three-picture strip. The phone switched from the outward lens to the selfie lens. The camera offered a magnified review and retakes. Slices, mosaics and exact half faces all used the same two shots. The earliest manual eye markers were retired when the tracker was ready.

## Two sensors in the emulator

Jonathan Perret’s emulator originally supplied a single scene. The native bench now injects a second plane at the second sensor, leaving the sensor’s mirror logic in place. In the interactive version, sensor start events select the two bundled portraits or the corresponding phone lenses. Review releases the live track.

## Eye alignment

A Pico face cascade and a compressed Pigo pupil localizer find an eye pair. Two consistent frames turn the oval green. A fresh search on the still corrects roll, size and position. An uncertain result leaves the same lens active. Splitting the models across RAM banks, shrinking the panel table to 259 entries and reusing a print buffer during capture made both models fit.

## Physical trial and diagnostic screen

The original RAM build `dd74a67e7f71cbf4` answered the WebUSB identity check on a 211646. On a physical trial portrait three ended early. Returning to the viewfinder alone could not distinguish a successful job from a safety stop. The diagnostic build now retains the stop reason and driver counters. A motor step count cannot prove that the paper moved.

## Full-height prints

The first strip used 736 image lines and 80 feed lines. Removing the labels and enlarging each full aligned square to 384 dots required 1,168 lines including two eight-line gaps. A comparison of both aligned source portraits preserved all 100,352 bytes. An intermediate build required three button presses.

The current strip starts with one PRINT. The app checks all three portraits first, then uses three guarded cycles with the supply off for five seconds between them. The third cycle advances an extra 80 lines for tearing. BACK during a countdown cancels the rest. No fault triggers an automatic retry. See the [driver notes](firmware/README.md) for the historical thermal measurements.

## Standalone repository

Extracted from the Pocket Dimensional development snapshot `eb5827f84e3089956f9bfbaf36e90a77ca135c3d`. The rendering and guarded print routines now live here as source. The build no longer extracts them from a separate game. The Mac packager assembles its launcher from source and pinned dependencies. Personal camera backups and test photographs are excluded.

The standalone builds are `02c524523b2553e2` and `cf1926eadb02c8d9` (diagnostic). Both Mac packages passed a file-only dry run. The web module rebuilt byte for byte with Zig 0.14.1. Of 90 transformed examples, 88 aligned within tolerance, one was rejected and one was wrong. Each moving sequence tracked 24 of 24 frames after acquisition. These fixtures contain only two people. The offline emulator ran the diagnostic firmware and exercised all three modes. The native bench recorded 1,248 rows per strip and tested paper and thermal faults. No physical validation is claimed for the new builds.

## Cold startup and tear clearance

The optional `python3 firmware/build_exquis.py "$VPC" "$PREFIX" --sensor` target builds into `out/sensor`. It reproduces the factory selector-0 pre-probe enable if needed, adds failure diagnostics and advertises `PD1000 - Cadavre exquis`. Build `27fc2c6bafa0bb19` passed the emulated WebUSB replacement, first-frame and recovery tests. A second bench with two face fixtures verified the complete strip. The [feed audit](firmware/README.md#paper-after-the-third-portrait) records the factory and current values. The reported incomplete last portrait could reflect insufficient physical clearance. The stock 80-row tail remains unchanged pending a measurement.

## More clearance after the third portrait

Build `22c0dcccc120ae17` changes the final advance from 80 to 120 blank rows after reports of incomplete tear clearance. The 384-dot portraits and two 8-row gaps are unchanged. The two-scene emulator printed 1,288 rows in slices, mosaic and halves. Each third power interval was under 8.0 seconds. The empty-roll, paper-loss, overheat, discard and expiry tests passed. The RC1 emulator also verified installation, cold startup and shutter recovery. Actual tear clearance remains to be checked on paper.

## Shutdown feedback

Build `3c5049ab1253d0d7` shows a 30-segment bilingual POWER gauge. Release before three seconds to resume the current side or portrait review. At three seconds the camera prompts for release, forgets the pair and powers off. This uses the game loop and leaves the active printer safety loop and recovery unchanged.

The RC1 emulator verified installation, cold startup, first frame and shutter recovery. A 1.75 s POWER press cancelled and a 3.72 s hold reached the release prompt and shut down on release. Neither interaction drove the print head. Slices, mosaic and halves each printed 1,288 rows in the sensor test, including the final 120 blank rows. Physical clearance remains unverified.

## Interrupted strips and factory feed

Build `b9d9da67a4f9c0ea` restores the 80-row final advance. The gaps remain 8 and 8 rows. The larger feed did not establish the cause of clipped images. Normal completion goes straight back to sensor A.

On a detected fault, the strip stops with the printer off. The alert identifies the portrait and counts. BACK discards the pair and cancels the rest. M switches language. When available, a fresh PRINT press after five seconds gives one more attempt for this portrait. A whole-row thermal or deadline stop can resume only after the motor, strobe, temperature-read and paper-check counts agree. Remaining rows are repacked and heat-checked before another bounded job. A roll change during the image requires a clearly labelled reprint of that portrait. A feed-only retry issues no heating pulses. No image is saved across power loss. An unanswered choice expires after 60 seconds.

The RC1 emulator verified installation, cold startup and recovery. Run `bash firmware/check.sh "$VPC" out/examples/a.raw --sensor` against the sensor build. With a permanent hot reading on portrait two, an early PRINT did nothing and BACK returned to sensor A without starting portrait three. In a separate two-scene bench with the injected ADC fault limited to two seconds, set ADC 150 at t=24 s and press PRINT at t=30.5 s. Portrait two resumed after 152 rows, printed its remaining 232 rows and fed 8. Portrait three finished with 80 rows of advance. The 73,728 heater masks matched the uninterrupted slices run. The emulator cannot rule out a seam on a physical roller.

## E8 · A software deadline could truncate a portrait

The initial diagnosis was that the last image remained behind the cutter. Increasing the final advance from 80 to 120 blank rows was a false lead for a timed-out job. Only a completed image reaches the feed loop. The original truncated portrait had no error log, so its specific cause remains unconfirmed. The subsequent hardware report on the shared driver was “Tirage interrompu · Délai impression · ADC 668 E8”. ADC 668 is band 2. E8 was the shared timeout code, distinct from the thermal stop at E9.

We used a 22 ms per row estimate as an 8.448 s deadline per portrait. A valid slow image could exceed it between half-rows. The original camera counts image rows without such a cutoff. Build `a0cc1e965cda1f81` removes the cumulative print, 3 s feed and 18 s power deadlines. PB6 can stay on longer than 18 s if work advances. The row counts, heat preflight, per-pulse and line limits, paper and thermistor checks, bounded ADC waits, manual progress watchdog and power-off cleanup remain. The five-second unpowered rests between portraits and the 8, 8, 80 advances are unchanged. The feed reads the clock to keep elapsed time accurate across 14-bit wraps. E8 remains reserved.

**Regression test.** In a temporary copy of the two-scene bench, add `if pb6 != 0 && pa9 == 0 && phases != 0 { self.base_ps += 2_000_000_000; }` inside the changed-phase branch of `head_write` in `emu-rs/core/src/lab.rs`. Run the slices test for 56 emulated seconds with ADC1 fixed at 668. This delays active motor transitions by 2 ms in the simulator only. Build `b9d9da67a4f9c0ea` stopped after 348 full rows plus half a row on the first portrait and never fed paper. The corrected run must finish three portraits, each 384 rows and 24,576 pulses. Check the 1,248-row strip with `firmware/check_strip.py`. Verify separately that heat during portrait two still stops the strip. A hardware trial is still needed.

The final slow run completed all three images with 73,728 pulses. Powered intervals measured 9.470, 9.470 and 10.855 seconds. The driver took 384 thermal samples and 768 paper readings during each image. RC1 emulation passed application replacement, first frame and shutter recovery.

The public WebUSB release is [05cb98e](https://pd1000-update.juliendorra.chatgpt.site/?v=05cb98e). Match build a0cc1e965cda1f81 before confirming on the camera. A previously open or cached page can still offer the old build.

## Direct WebUSB return

Release 677cbfb625b5f9bc adds a fixed return to the resident RC1 updater from sensor A. The handoff stays closed on sensor B, during review and during printing. Verified the cold boot, early SHUTTER, direct return to READY and unchanged flash in the emulator. A stale build ID was refused. Public WebUSB version 9 includes this build. USB re-enumeration on a physical camera remains to be tested.

## Shared camera library · Cadavre exquis · be72b35e59d3278d

Pinned printer-cam-lib at e409781. The library owns the 1.5-second shutdown gauge, display, sensor startup, printing, error prompts, USB handoff and packaging. RC1 installation preserved every byte outside the application slot in the emulator. Cold boot, an early release, a completed shutdown, warm return to the updater, failed transmission, damaged updater and stale build checks passed.

The portrait review now uses the common button icons. The triptych keeps its three 384-row jobs with 8, 8 and 80 rows of feed and the portrait-specific pulse limit. The two-scene emulator matched the previous strip PNG byte for byte. The first idle lens remains the return point for changing games.

A generated descriptor initially contained a literal product placeholder. The release step now verifies the USB name in the compiled application. These tests used Jonathan Perret’s emulator and instrumented benches. A physical camera has yet to confirm this build.

## RC1 game 957ac463ee5d0464 · Per-pixel LCD colour

Pinned [printer-cam-lib 1f10e1b](https://github.com/juliendorra/printer-cam-lib/commit/1f10e1b8e79d091f17bba959cb50d121e5cf4a2a) for [issue 1](https://github.com/juliendorra/printer-cam-lib/issues/1). Indexed overlay 0 keeps the colour of individual pixels even at odd coordinates. Frames exceeding 255 distinct colours fall back to NV21.

One PRINT now starts all three preflighted portraits without either five-second intermission. The printer supply still cycles between jobs with fresh checks. BACK no longer cancels between successful portraits. The lockout before a user-requested retry after a fault stays in place. The two gaps remain 8 rows each and the final feed remains 80 rows.

The old bench faults at the palette address. Rebuilt the bench from d91a62b3 using the native selfie input and explicit C RAM segments. Both the preceding public build and the first candidate reached 200.223 µs between simulated GPIO edges at 120 units. The new build reserves one unit for GPIO overhead, keeping the 200 µs assertion. All three modes peaked at 198.557 µs under the ADC 812 fixture. The installed slices run produced identical dot masks to the previous public build across all 73,728 strobes.

For each mode the installed game printed 3 × 384 image rows, 1,248 rows with feeds, with 0.152–0.157 seconds between power cycles. The thermistor was read 384 times per portrait. Simulated paper loss stopped the first portrait and heat stopped the second without starting the third. Simulated time and temperature do not establish the physical thermal response.

Verified the RC1 game installation in the update bench. Jonathan Perret’s vpcemu d91a62b3 with cache simulation and flash ID 856015 booted the installed game, displayed the first sensor frame, cancelled a short POWER hold and powered off on a longer hold. Physical LCD confirmation is pending. The loader is unchanged.
