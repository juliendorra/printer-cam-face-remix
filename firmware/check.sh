#!/bin/bash
# Test only the two-scene bench. Never opens a physical USB device.
set -euo pipefail
upstream=$(realpath "$1")
scene=$(realpath "$2")
cd "$(dirname "$0")/.."
build=out/exquis-square
if [[ ${3:-} == --report ]]; then build=out/exquis-report; fi
if [[ ${3:-} == --sensor ]]; then build=out/sensor; fi
mkdir -p "$build/check"
export VPCEMU_TIMER3=1 VPCEMU_ADC1=812 VPCEMU_PAPER=present VPCEMU_SENSOR=1 VPCEMU_DVP=1 VPCEMU_TE_MS=16.7
export VPCEMU_SPR=8000=00000280,8004=00000022,8044=0000001e,800c=0000f8f6,804c=0000dbfc,808c=0000a000,810c=0000fffc,838c=0000ffff,8868=0456da2e,8848=01014003,884c=80000001,8850=37010001,8348=00000b43,9090=0000008f,9094=00000080

# The current emulator accepts SDK memory segments via --ram. Its ELF
# loader expects a Rust vpc note which the C firmware does not carry.
python3 - "$build/printer5/build/pd1000.manifest.json" >"$build/check/ram.args" <<'PYTHON'
import json,sys
from pathlib import Path
path=Path(sys.argv[1])
m=json.loads(path.read_text())
print('--entry',format(m['entry'],'x'),sep='\n')
for segment in m['segments']:
    print('--ram',format(segment['address'],'x')+':'+str(path.parent/segment['file']),sep='\n')
PYTHON
ram=()
while IFS= read -r arg; do ram+=("$arg"); done <"$build/check/ram.args"

exquis_case() {
    local base="$build/check/$1"
    shift
    "out/exquis/bench/bench" "${ram[@]}" \
        --selfie-scene out/exquis/bench/selfie.raw --flash-id 856015 --no-bootrom --flash "$upstream/dumps/stock-flash.bin" \
        --scene "$scene" --head-log "$base.head" \
        --key 3.2:SHUTTER:0.21 --key 5.7:SHUTTER:0.21 \
        --shot 2.8:"$base-a.png" --shot 5.1:"$base-b.png" --shot 7.3:"$base-review.png" \
        "$@" >"$base.log" 2>&1
    grep -F '0 bytes exchanged with the SPI flash' "$base.log"
    grep -F 'EXQUIS side 0' "$base.log"
    grep -F 'EXQUIS side 1' "$base.log"
    grep -F 'EXQUIS review' "$base.log"
}
exquis_print() {
    local base="$build/check/$1"
    exquis_case "$@" --seconds 48 --key 10.1:PRINT:0.24 \
        --shot 21:"$base-two.png" --shot 33:"$base-three.png" --shot 46:"$base-end.png" --paper "$base.png"
    test "$(grep -c 'print done lines 384 feed 8 strobes 24576' "$base.log")" -eq 2
    grep 'print done lines 384 feed 80 strobes 24576' "$base.log"
    test "$(grep -c 'therm 384 paper 768' "$base.log")" -eq 3
    grep '1248 dot rows' "$base.log"
    python3 firmware/check_strip.py "$base.head"
}
out="$build/check"
exquis_print slices &
one=$!
exquis_print mosaic --key 7.7:SHUTTER:0.21 --shot 8.2:"$out/mosaic-view.png" \
    --key 8.6:UP:0.21 --shot 9.1:"$out/mosaic-zoom.png" --key 9.4:DOWN:0.21 &
two=$!
exquis_print halves --key 7.7:SHUTTER:0.21 --key 8.3:SHUTTER:0.21 --shot 8.9:"$out/halves-view.png" &
three=$!
wait "$one"
wait "$two"
wait "$three"
grep 'EXQUIS mode 1' "$out/mosaic.log"
grep 'EXQUIS mode 2' "$out/halves.log"
if [[ ${3:-} == --sensor ]]; then
    # Press PRINT during the five-second fault lockout. Hold the alert until BACK. Do not start photo three.
    exquis_case late --key 8:PRINT:0.23 --adc1-at 20:150 --key 22:PRINT:0.23 \
        --shot 27:"$out/late-fr.png" --key 27.3:M:0.22 --shot 28:"$out/late-en.png" \
        --key 29:BACK:0.25 --shot 32:"$out/late-back.png" --seconds 33
    grep 'head got hot lines' "$out/late.log" | grep 'feed 0'
    test "$(grep -c 'PD1000 print ' "$out/late.log")" -eq 2
    test "$(grep -c '^P ' "$out/late.head")" -eq 4
    test "$(grep -c 'S0: start' "$out/late.log")" -eq 2
fi
if [[ ${3:-} == --report ]]; then
    # A late fault in photo two must not restart or proceed to photo three.
    exquis_case late --key 8:PRINT:0.23 --adc1-at 20:150 --seconds 34
    grep 'head got hot lines' "$out/late.log" | grep 'feed 0'
    test "$(grep -c 'PD1000 print ' "$out/late.log")" -eq 2
    test "$(grep -c '^P ' "$out/late.head")" -eq 4
    for name in hot paper; do
        flags=(--adc1-at 11:150)
        if [[ "$name" == paper ]]; then flags=(--paper-sensor out:11); fi
        exquis_case "$name" --key 8:PRINT:0.23 "${flags[@]}" --key 14:PRINT:0.25 \
            --shot 14:"$out/$name-fr.png" --key 14.3:M:0.2 --shot 15:"$out/$name-en.png" --seconds 19
        test "$(grep -c 'PD1000 print ' "$out/$name.log")" -eq 1
        test "$(grep -c 'S0: start' "$out/$name.log")" -eq 1
    done
    grep 'head got hot lines' "$out/hot.log" | grep 'feed 0'
    grep 'paper ran out lines' "$out/paper.log" | grep 'feed 0'
    exit 0
fi
exquis_case discard --seconds 11 --key 7.6:BACK:0.25 --key 8.9:BACK:0.25 --shot 10.6:"$out/again.png"
if grep -q '^S ' "$out/discard.head"; then exit 1; fi
exquis_case empty --seconds 12 --key 8.0:PRINT:0.25 --paper-sensor none
grep -F 'no paper lines 0 feed 0 strobes 0' "$out/empty.log"
exquis_case interrupted --seconds 15 --key 8.0:PRINT:0.25 --paper-sensor out:12
grep -F 'stopped: paper ran out' "$out/interrupted.log" | grep -F 'feed 0'
exquis_case thermal --seconds 14 --key 8.0:PRINT:0.25 --adc1-at 12:150
grep -F 'stopped: head got hot' "$out/thermal.log" | grep -F 'feed 0'
exquis_case expiry --seconds 68 --shot 67.8:"$out/expiry-again.png"
test "$(grep -c 'S0: start' "$out/expiry.log")" -eq 2
if grep -q '^S ' "$out/expiry.head"; then exit 1; fi
