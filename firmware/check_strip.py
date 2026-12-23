"""Audit three individual guarded portrait jobs in the emulator head log."""
import sys
from pathlib import Path
cycles=[]
live=False
for row in Path(sys.argv[1]).read_text().splitlines():
    e=row.split()
    if not e: continue
    assert e[0]!='X'
    if e[0]=='P':
        assert int(e[2])==int(not live)
        live=not live
        if live:
            start=float(e[1])
            if cycles: assert start-previous_off>=5.0
            pulses=0
        else:
            assert pulses==384*64
            previous_off=float(e[1])
            duration=previous_off-start
            assert 0<duration<18
            cycles.append(round(duration,3))
    if e[0]=='S':
        assert live and e[3:5]==['1','0']
        pulses+=1
assert len(cycles)==3 and not live
print('Three portrait power cycles (seconds)',cycles)
