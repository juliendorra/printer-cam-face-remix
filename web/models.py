"""Pack Pigo v1.4.5 cascade/puploc, or emit a temporary C include."""
from pathlib import Path
import hashlib,sys,struct,math
folder=Path(__file__).resolve().parent/'models'
def pack(src):
    data=Path(src).read_bytes()
    assert hashlib.sha256(data).hexdigest()=='aa01adf34e5af6ed333be75e934275fc39fba2b63790cb340353b2d459c96ccc'
    assert struct.unpack_from('<IfII',data)==(5,0.800000011920929,20,10)
    p=16
    with (folder/'pupils.bin').open('wb') as f:
        for i in range(100):
            f.write(data[p:p+4092])
            p+=4092
            # Signed square-root companding gives small displacements finer steps.
            vals=struct.unpack_from('<2048f',data,p)
            f.write(bytes(round(math.copysign(math.sqrt(abs(v)*32768),v))&255 for v in vals))
            p+=8192
    assert p==len(data)
def emit(target):
    with open(target,'w') as f:
        f.write('#ifndef EX_MODEL\n#define EX_MODEL(s)\n#endif\n')
        for name,filename,size in [('faces','facefinder',209688),('pupils','pupils.bin',614000)]:
            data=(folder/filename).read_bytes()
            assert len(data)==size
            f.write(f'static const uint8_t ex_{name}[] EX_MODEL(".ex_{name}") = {{\n')
            for i in range(0,len(data),64):
                f.write(','.join(map(str,data[i:i+64]))+',\n')
            f.write('};\n')
if __name__=='__main__':
    if sys.argv[1]=='pack':pack(sys.argv[2])
    else:emit(sys.argv[1])
