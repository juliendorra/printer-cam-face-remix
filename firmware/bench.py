"""Build the two-scene bench with native overlay and selfie support."""
import subprocess, sys
from pathlib import Path
import build

# The SDK's older emulator faults at the palette address on the first frame.
EMU='d91a62b3894323cca0bc5c759d580f9772aee14b'
folder=Path(__file__).resolve().parents[1]/'out/exquis/bench'
luma=Path(sys.argv[2]).read_bytes()
assert len(luma)==640*480
build.export(Path(sys.argv[1]).resolve(),EMU,folder,'emu/core/src','emu/cli/src',
             'rust-sdk/kernel/src/elf.rs','dumps/bootrom.bin','dumps/bootrom-hidden.bin')
(folder/'selfie.raw').write_bytes(luma)
rust=['rustc','--edition','2021','-O']
subprocess.run(rust+['--crate-name','vpc_core','--crate-type','rlib','emu/core/src/lib.rs','-o','libvpc_core.rlib'],cwd=folder,check=True)
subprocess.run(rust+['emu/cli/src/main.rs','--extern','vpc_core=libvpc_core.rlib','-o','bench'],cwd=folder,check=True)
