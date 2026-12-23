"""Measure the instrumented emulator's per-line thermal work, build 08ce78cec28d0d27.

In a copy of the two-scene bench, insert just before let insn in cpu.rs:
    if matches!(pc,0x02188190|0x021881a0|0x02188294) {
        crate::elog!(self,"HEAT_SAMPLE {:08x} {}",pc,cy);
    }
Recompile only the simulator as in bench.py. Pass its slices log as argument.
The first address sets up the ADC call, the second is just after return,
and the third is after band selection and pulse adjustment. Recheck addresses
in pd1000.disasm for any other ELF. No thermal controls are disabled.
"""
from pathlib import Path
import re,sys
s=Path(sys.argv[1]).read_text()
assert 'EXQUIS RAM 08ce78cec28d0d27' in s and 'CPU clock 144000000 Hz' in s
data=re.findall(r'HEAT_SAMPLE ([0-9a-f]+) (\d+)',s)
assert [pc for pc,_ in data]==['02188190','021881a0','02188294']*(3*384)
cycles=[int(n) for _,n in data]
ticks=[int(n) for n in re.findall(r'continuous ticks (\d+) supply',s)]
assert len(ticks)==3 and s.count('therm 384 paper 768')==3
print_time=sum(ticks)/32768
for label,index in [('ADC including setup',1),('Whole thermal check',2)]:
    elapsed=sum(cycles[i+index]-cycles[i] for i in range(0,len(cycles),3))/144000000
    print(f'{label} {elapsed*1e6/1152:.2f} us/line, {elapsed*1000:.2f} ms total, {100*elapsed/print_time:.3f}% of {print_time:.3f} s printing')
