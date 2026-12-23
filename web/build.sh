#!/bin/sh
set -eu
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -f "$tmp/model.h"; rmdir "$tmp"' EXIT
python3 models.py "$tmp/model.h"
"${ZIG:-zig}"  cc -I"$tmp" -target wasm32-freestanding -Oz -nostdlib -Wl,--no-entry -Wl,--export=frame -Wl,--export=locate -Wl,--export=compose -Wl,--export=clear_frames -Wl,--export=follow -Wl,--export=reset_track -Wl,--export=portrait wasm.c -o exquis.wasm
