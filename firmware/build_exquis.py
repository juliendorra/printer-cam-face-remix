"""Stage the pinned 211646 C drivers in out/exquis and compile a separate RAM app."""
from pathlib import Path
import shutil,sys,subprocess
here=Path(__file__).resolve().parent
cam=here.parent
import build,release_game

def prepare(root,prefix,report=False):
    build.OUT=cam/('out/exquis-report' if report else 'out/exquis-square')
    if "--sensor" in sys.argv[3:]:build.OUT=cam/"out/sensor"
    app=build.stage(root)
    if "--sensor" in sys.argv[3:]:
        import sensor_boot
        sensor_boot.prepare(app,'Cadavre exquis')
    # Preserve adaptive pulse reduction even for the shorter portrait jobs.
    driver=app/'printer_stock.c'
    assert driver.read_text().count('if (width > 512u)')==1
    driver.write_text(driver.read_text().replace('if (width > 512u)','if (width >= 384u)'))
    shutil.copyfile(here/'app.h',app/'game.h')
    if report:
        shutil.copyfile(here/'print_report.h',app/'print_report.h')
        (app/'game.h').write_text('#define EX_REPORT 1\n'+(here/'app.h').read_text())
    shutil.copyfile(cam/'web/exquis.h',app/'exquis.h')
    lab=cam/'web'
    shutil.copyfile(lab/'tracker.h',app/'tracker.h')
    subprocess.run([sys.executable,lab/'models.py',app/'model.h'],check=True)
    ld=app/'printer5.ld'
    ld.write_text(ld.read_text().replace(' .extra_bss (NOLOAD)', ''' .ex_faces : ALIGN(32) { *(.ex_faces) } > EXTRA_RAM
 .ex_pupils : ALIGN(32) { *(.ex_pupils) } > CODEC_RAM
 .extra_bss (NOLOAD)'''))
    release_game.usb(app,extra=' && !sensor_index',switch='--sensor' in sys.argv[3:])
    subprocess.run(['make','-j4','PREFIX='+str(prefix)],cwd=app,check=True)
    symbols=subprocess.check_output([prefix/'bin/or1k-appotech-elf-nm',app/'build/pd1000.elf'],text=True)
    assert 'pd_receiver' in symbols and 'apx_debug_poll' in symbols
    assert not any(token in symbols for token in ('apx_spi_program','apx_spi_erase','apx_sd_write'))
    if '--sensor' in sys.argv[3:]:
        release_game.package(app/'build/pd1000.manifest.json',build.OUT/'duo.pd2')

if __name__=='__main__':
    prepare(*[Path(p).resolve() for p in sys.argv[1:3]],report=sys.argv[3:]==["--report"])
