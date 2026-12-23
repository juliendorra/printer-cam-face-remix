"""Stage the pinned 211646 C drivers in out/exquis and compile a separate RAM app."""
from pathlib import Path
import shutil,sys,subprocess
here=Path(__file__).resolve().parent
cam=here.parent
import build

def prepare(root,prefix,report=False):
    build.OUT=cam/('out/exquis-report' if report else 'out/exquis-square')
    if "--sensor" in sys.argv[3:]:build.OUT=cam/"out/sensor"
    app=build.stage(root)
    if "--sensor" in sys.argv[3:]:
        import sensor_boot
        sensor_boot.prepare(app)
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
    # Same limited USB protocol as the PD1000 RAM build. Keep the USB
    # handoff and bounded test receiver. No arbitrary memory/driver access.
    debug=app.parent/'appotech-sdk/src/debug.c'
    s=debug.read_text()
    a=s.index('    else if(operation==APXD_STORAGE',s.index('static void dispatch('))
    b=s.index('    put32(response+16,output)',a)
    s=s[:a]+'''    else if(operation==16 && space==APXD_MEMORY && width==1){
        status=pd_receiver(address,request+24,length,response+24);
        output=status?0:PD_REPLY;
    }else status=APXD_UNSUPPORTED;
'''+s[b:]
    a=s.index('expected=24+((')
    s=s[:a]+'expected=24+(request[5]==16?length:0)'+s[s.index(';',a):]
    receiver=(here/'receiver.h').read_text()
    s=s.replace('void apx_debug_reset(void) { received',receiver+'\nvoid apx_debug_reset(void) { pd_cancel();received')
    s=s.replace('static int protected_range(', 'static int __attribute__((unused)) protected_range(')
    s=s.replace('    apx_usb_poll();','''    apx_usb_poll();
    if(pd_report()==1 && apx_ticks()-request_start>5u*32768u){pd_cancel();report=3;}''')
    if '--sensor' in sys.argv[3:]:
        import change_game
        s=change_game.prepare(app,s,'game.h',here/'verify.h',' && !sensor_index')
    debug.write_text(s)
    # Upstream reports all non-Silvergear boards as one camera without a
    # printer. Correct just this build's manifest to describe this target.
    meta=app.parent/'appotech-sdk/tools/manifest.py'
    caps="'cameras':2 if args.board=='silvergear-3222882' else 1,'printer':args.board=='silvergear-3222882'"
    assert meta.read_text().count(caps)==1
    meta.write_text(meta.read_text().replace(caps,"'cameras':2,'printer':True"))
    subprocess.run(['make','-j4','PREFIX='+str(prefix)],cwd=app,check=True)
    symbols=subprocess.check_output([prefix/'bin/or1k-appotech-elf-nm',app/'build/pd1000.elf'],text=True)
    assert 'pd_receiver' in symbols and 'apx_debug_poll' in symbols
    assert not any(token in symbols for token in ('apx_spi_program','apx_spi_erase','apx_sd_write'))
if __name__=='__main__':
    prepare(*[Path(p).resolve() for p in sys.argv[1:3]],report=sys.argv[3:]==["--report"])
