"""One fixed Vision 211646 build. Default is file verification, no USB."""
import hashlib
import json
import os
from pathlib import Path
import sys
import time

base=Path(__file__).resolve().parent
if sys.version_info<(3,9):
    sys.exit('Python 3.9 or newer required.')
manifest=base/'ram/pd1000.manifest.json'
wheel=base/'pyusb-1.3.1-py3-none-any.whl'
for path,expected in [(manifest,'__MANIFEST_SHA__'),
                      (wheel,'bf9b754557af4717fe80c2b07cc2b923a9151f5c08d17bdb5345dac09d6a0430')]:
    if hashlib.sha256(path.read_bytes()).hexdigest()!=expected:
        sys.exit('Incorrect file: '+path.name)
sys.path[:0]=[str(base/'tools'),str(base/'apxtool/src'),str(wheel)]
import usb.core
from apxtool.debug import DebugClient
import camusb, ramlaunch
build='__BUILD_ID__'
camusb.reference_rom()
ramlaunch.D.load_manifest(manifest)
args=sys.argv[1:]
if args in ([],['--dry-run']):
    sys.argv=['ramlaunch',str(manifest),'--dry-run']
    ramlaunch.main()
    sys.exit(0)
if args!=['--ram'] or sys.platform!='darwin' or os.geteuid()!=0:
    sys.exit('For RAM launch on macOS, use Launch.command.')
lib=next((str(Path(p)/'libusb-1.0.dylib') for p in ['/opt/homebrew/lib','/usr/local/lib'] if (Path(p)/'libusb-1.0.dylib').is_file()),None)
if not lib:
    sys.exit('libusb missing. Run brew install libusb first.')
os.environ['KDC_LIBUSB']=camusb.LIBUSB=lib
if camusb.SOCKET.exists():
    sys.exit('Close the existing broker before using this standalone package.')
seen=camusb.Direct().call('seen')
sys.path.insert(0,str(base))
from usb_mode import report
if report(seen,'libusb')!=0:
    sys.exit('No launch attempted.')
sys.argv=['ramlaunch',str(manifest)]
ramlaunch.main()
import apxd
for attempt in range(6):
    try:
        client=apxd.client()
        try:
            info=client.info()
        finally:
            client.transport.close()
        if info.get('build_id')!=build or not str(info.get('board','')).startswith('vision-211646'):
            sys.exit('Unexpected running board or build. Check the screen before using the camera.')
        print('VERIFIED: Cadavre Exquis in RAM, build '+build)
        break
    except Exception:
        time.sleep(.5)
else:
    sys.exit('Launch sent but USB confirmation unavailable. Check the camera screen. Do not retry while running.')
