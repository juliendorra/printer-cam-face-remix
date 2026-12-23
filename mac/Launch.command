#!/bin/zsh
set -eu
cd -- "${0:A:h}"
export PATH="/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin"
python_bin="$(command -v python3)" || { echo "Install Python 3.9+ first."; exit 1; }
shasum -a 256 -c SHA256SUMS
"$python_bin" -I -B -S launch.py --dry-run
if [[ "${1:-}" == "--dry-run" ]]; then exit 0; fi
if [[ "$(uname -s)" != "Darwin" || $# != 0 ]]; then exit 1; fi
"$python_bin" -I -B -S usb_mode.py || { echo "No launch attempted."; exit 1; }
if [[ ! -f /opt/homebrew/lib/libusb-1.0.dylib && ! -f /usr/local/lib/libusb-1.0.dylib ]]; then
  echo "Install libusb first with: brew install libusb"
  exit 1
fi
echo
echo "Only Vision Print Camera model 211646. Temporary RAM launch."
echo "This experimental build can operate the thermal printer. No automatic print."
echo "Connect only that camera, powered on, with a backed-up FAT32 card."
echo "Use Disk Utility > View > Show All Devices. Unmount the camera card's volumes."
echo "Leave the camera plugged in. Do not eject the USB device or interrupt the transfer."
echo "Check the camera label and unmount the card before continuing."
read -r "answer?Press Return to launch in RAM, or Ctrl-C to cancel. "
echo "macOS will ask for your local administrator password for USB access."
sudo "$python_bin" -I -B -S launch.py --ram
