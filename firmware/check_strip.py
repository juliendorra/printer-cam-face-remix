"""Audit three individual guarded portrait jobs in the emulator head log."""
import sys
from pathlib import Path
cycles=[]
gaps=[]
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
            if cycles:
                gaps.append(round(start-previous_off,4))
                assert 0 <= start-previous_off < 1.0, gaps
            pulses=0
            tail=0
        else:
            assert pulses==384*64
            # Only the third portrait needs enough paper to clear the cutter.
            assert tail==4*(8,8,80)[len(cycles)]
            assert start < last_heat < float(e[1])
            previous_off=float(e[1])
            duration=previous_off-start
            cycles.append(round(duration,3))
    if e[0]=='S':
        assert live and e[3:5]==['1','0']
        assert float(e[2]) <= 200
        pulses+=1
        last_heat=float(e[1])
        tail=0
    if e[0]=='M' and e[2]!='0':
        assert live
        tail+=1
assert len(cycles)==3 and not live
print('Three portrait power cycles (seconds)',cycles)
print('Between portraits (seconds)',gaps)
