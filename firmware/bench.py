"""Rebuild vpcemu-rs with two scene fixtures. No changes in the camera checkout."""
import sys,subprocess
from pathlib import Path
cam=Path(__file__).resolve().parents[1]
import build
folder=cam/'out/exquis/bench'
build.export(Path(sys.argv[1]).resolve(),build.VPC,folder,'emu-rs/core/src','emu-rs/cli/src')
src=folder/'emu-rs/core/src'
# Command-line --scene provides the front photo. The second fixture
# goes to the emulated sensor, so its mirror bit still applies.
luma=Path(sys.argv[2]).read_bytes()
assert len(luma)==640*480
(src/'selfie.raw').write_bytes(luma)
p=src/'lab.rs'
s=p.read_text()
needle='if let Some(scene) = &lab.opt.scene {'
assert s.count(needle)==1
p.write_text(s.replace(needle,needle+'\n            let scene: &[u8] = if s==1 {include_bytes!("selfie.raw")} else {scene};'))
p=src/'soc.rs'
p.write_text(p.read_text().replace('[0x5e, 0x40, 0x15]','[0x85, 0x60, 0x15]'))
rust=['rustc','--edition','2021','-O']
subprocess.run(rust+['--crate-name','vpc_core','--crate-type','rlib',str(src/'lib.rs'),'-o','libvpc_core.rlib'],cwd=folder,check=True)
subprocess.run(rust+['emu-rs/cli/src/main.rs','--extern','vpc_core=libvpc_core.rlib','-o','bench'],cwd=folder,check=True)
