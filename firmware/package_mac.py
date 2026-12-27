"""Bundle only the verified 211646 RAM launcher and this Exquis build."""
from pathlib import Path
import hashlib, json, shutil, subprocess, sys, tempfile

import argparse
import build as pinned

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('upstream', type=Path)
parser.add_argument('wheel', type=Path)
parser.add_argument('output', type=Path)
parser.add_argument('--apxtool', type=Path)
parser.add_argument('--report', action='store_true')
args = parser.parse_args()
upstream, output, report = args.upstream.resolve(), args.output.resolve(), args.report
apxtool = args.apxtool or upstream/'apxtool'
src = Path(__file__).resolve().parents[1]/'mac'
if output.suffix != '.zip' or output.stem in ('', '.', '..'):
    raise SystemExit('Choose a .zip output filename')
build = Path(__file__).resolve().parents[1] / ('out/exquis-report' if report else 'out/exquis-square') / 'printer5/build'
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

with tempfile.TemporaryDirectory() as tmp:
    target = Path(tmp) / output.stem
    target.mkdir()
    for name in ('Check-USB.command', 'Launch.command', 'usb_mode.py', 'launch.py'):
        shutil.copy(src/name, target/name)
    # Use the same host tools as the tested launcher. Only the Homebrew
    # library lookup differs from upstream, and its result is hash checked.
    pinned.export(upstream, pinned.VPC, target, 'LICENSE', 'tools/apxd.py',
                  'tools/camusb.py', 'tools/doomlaunch.py', 'tools/ramlaunch.py')
    pinned.export(apxtool, 'ae9d5056039157d90905c4ba87ac645e8a59209e', target/'apxtool',
                  'LICENSE', 'research/jt5295-rom-00100000-64k.bin', 'src/apxtool/__init__.py',
                  'src/apxtool/debug.py', 'src/apxtool/errors.py')
    pinned.export(upstream/'appotech-sdk', pinned.SDK, target/'sdk', 'LICENSE')
    (target/'sdk/LICENSE').rename(target/'SDK-LICENSE')
    (target/'sdk').rmdir()
    tool = target/'tools/apxd.py'
    tool.write_text(tool.read_text().replace('import json, sys', 'import json, os, sys')
                    .replace("lambda _: '/opt/homebrew/lib/libusb-1.0.dylib'",
                             "lambda _: os.environ.get('KDC_LIBUSB', '/opt/homebrew/lib/libusb-1.0.dylib')"))
    shutil.copyfile(args.wheel, target/'pyusb-1.3.1-py3-none-any.whl')
    for row in (src/'dependencies.sha256').read_text().splitlines():
        sha, file = row.split()
        if digest(target/file) != sha:
            raise ValueError('Unrecognized dependency ' + file)
    ram = target / 'ram'
    ram.mkdir()
    manifest = 'pd1000.manifest.json'
    conf = json.loads((build / manifest).read_text())
    assert conf['board'] == 'vision-211646' and conf['entry'] == 0x02180000
    assert conf['capabilities'] == {'cameras': 2, 'printer': True}
    for name in [manifest] + [seg['file'] for seg in conf['segments']]:
        assert Path(name).name == name
        shutil.copyfile(build / name, ram / name)
    launch = target / 'launch.py'
    code = launch.read_text().replace('__MANIFEST_SHA__', digest(ram/manifest))
    launch.write_text(code.replace('__BUILD_ID__', conf['build_id']))
    readme = target / 'README.txt'
    steps = (src/'steps.txt').read_text()
    credits = (src/'credits.txt').read_text()
    readme.write_text(f"""Cadavre Exquis | Temporary RAM app | Vision Print Camera 211646 ONLY
Build {conf['build_id']} · Experimental · Tested in the emulator only.
The launcher has passed a dry run. The Mac USB transfer and this exact build
still need a hardware test. PRINT can drive a real thermal head and motor.
Power cycling returns to stock. The app saves no images to the card or flash.
Use a spare backed-up card for stock USB startup. Keep it in until powered off.
Check-USB.command shows USB mode without sudo.

{steps}
On the camera
Ask both people first. Wait for the green oval. Take A with SHUTTER
on the outward lens. Wait for B and take your selfie with SHUTTER. M switches
between French and English. SHUTTER cycles slices, mosaic and halves on the
review screen. Use UP/DOWN to inspect each mix. BACK retakes B.
BACK again in the B view discards A too. B and review each expire after 60 s.

For a first check, discard. Only press PRINT from review if the printer is
cool, has paper and the exit is clear. Press PRINT once for all three photos.
The printer turns off for five seconds between portraits. Leave the strip
intact. BACK cancels the rest during either countdown.
Never repeat a stalled print. Keep connected.
Once idle, hold POWER for 1.5 seconds. Unplug after shutdown.

Sur l'appareil
Avec l'accord des deux personnes, attendez que l’ovale devienne vert.
Déclenchez une fois pour votre partenaire (A). Attendez le changement de
capteur puis déclenchez pour votre selfie (B). M change la langue. HAUT et
BAS agrandissent les portraits. Depuis l’aperçu, le déclencheur alterne
bandes, mosaïque et moitiés. RETOUR reprend B, puis RETOUR annule A.
Appuyez une seule fois sur IMPRIMER pour les trois portraits. L'imprimante
s'éteint cinq secondes entre les portraits. Ne déchirez pas la bande.
Pendant le décompte, RETOUR annule les portraits restants.
Laissez la carte et le câble en place. À l'arrêt du mécanisme, maintenez
POWER 1,5 seconde. Débranchez uniquement après extinction.

https://github.com/juliendorra/printer-cam-face-remix
{credits}""")
    if report:
        readme.write_text("""PRINT REPORT • One strip per session. Press PRINT once for all three photos.
Use only after an uninterrupted normal feed is known to be safe and the printer
has cooled. Stop if paper is jammed, there was unusual heat, noise or smell,
or the mechanism may have stalled. Do not retry a stalled job.
When the final report appears, photograph it. M changes language. Hold POWER
1.5 seconds to shut down. Do not run WebUSB or Stage.command with this kit.

RAPPORT D'IMPRESSION • Une bande par session. Un seul appui pour les trois photos.
Attendez le refroidissement. En cas de bourrage, de blocage possible, de bruit,
de chaleur ou d'odeur inhabituels, ne relancez pas l'impression. Photographiez
le rapport après l'arrêt. M change la langue. POWER 1,5 seconde pour éteindre.

"""+readme.read_text().replace('out/exquis-square/', 'out/exquis-report/'))
    shutil.copyfile(src.parent/'web/licenses.txt',target/'MODEL-LICENSES.txt')
    files = sorted(p for p in target.rglob('*') if p.is_file())
    (target/'SHA256SUMS').write_text(''.join(f'{digest(f)}  ./{f.relative_to(target)}\n' for f in files))
    subprocess.run(['zsh','Launch.command','--dry-run'],cwd=target,check=True)
    shutil.make_archive(str(output.with_suffix('')),'zip',tmp,target.name)
