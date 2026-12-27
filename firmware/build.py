"""Game inputs for the shared, pinned 211646 build."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'lib/printer-cam/tools'))
from camera import export,VPC,SDK,USB,stage as common_stage
OUT=HERE.parent/'out/exquis-square'
def stage(root):
    return common_stage(root,OUT,HERE.glob('*.h'),stream=False)
