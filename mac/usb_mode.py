"""Read macOS's cached USB registry. Never open a device, mount a disk or send commands."""
import plistlib
import subprocess
import sys

storage='0219:3280'
webcam='1908:3282'
loader='1908:3319'

def devices(node):
    if isinstance(node, dict):
        vid,pid=node.get('idVendor'),node.get('idProduct')
        if vid in (0x0219,0x1908) and isinstance(pid,int):
            yield f'{vid:04x}:{pid:04x}'
        yield from devices(node.get('IORegistryEntryChildren',[]))
    elif isinstance(node,list):
        for child in node:
            yield from devices(child)

def report(ids,source):
    print(source+' • '+(', '.join(ids) if ids else 'no matching USB IDs'))
    if sum(ids.count(code) for code in (storage,webcam,loader))>1:
        print('Multiple matching devices. Connect only one camera and check again.')
    elif webcam in ids:
        print('Webcam mode (1908:3282). The stock firmware did not accept a memory card.\nUse the Mac webcam emulator now, or insert a compatible FAT32 card with power off, then reconnect.')
    elif loader in ids:
        print('Loader or running application (1908:3319). Do not interrupt a transfer. Once idle, power-cycle to return to stock.')
    elif storage in ids:
        print('Storage mode (0219:3280). Verify the 211646 label before launch. This check alone does not identify the model.')
        return 0
    elif ids:
        print('Unknown USB mode. Stop here and report the IDs above.')
    else:
        print('Mac cannot see a matching camera here. Check power, data cable and accessory permission on the unlocked Mac.')
    return 1

def main():
    try:
        tree=plistlib.loads(subprocess.check_output(['/usr/sbin/ioreg','-a','-l','-p','IOUSB'],timeout=12))
    except (OSError,ValueError,plistlib.InvalidFileException,subprocess.SubprocessError):
        print('Could not read the macOS USB registry. Check System Information > USB.')
        return 2
    return report(list(devices(tree)),'macOS USB')

if __name__=='__main__':
    sys.exit(main())
