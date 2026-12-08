"""Package the Rev 5 fabrication layers with their licence and source notice."""
from pathlib import Path
import argparse
import zipfile

ROOT = Path(__file__).resolve().parents[1]
FILENAME = 'RGBtoHDMI_Paula_Rev5_Gerbers_PROTOTYPE.zip'
NOTICE = '''RGBtoHDMI + Paula Audio, Rev 5
Independent modification for Paul, 8 December 2026.

Based on hoglet67/RGBtoHDMI, including Roger Lueder (Bloodmosher)'s
V1.1 Amiga video-slot adapter. Original notices are retained.

Licence: GNU GPL version 3. See LICENSE.txt for the complete licence.
Editable source, build scripts, original files and technical checks:
https://github.com/HoodPaul/RGBtoHDMI/tree/master/kicad_AmigaAdapter/VideoSlot/UKC_JMC_Paula
Original project: https://github.com/hoglet67/RGBtoHDMI

UK Computing and JMC branding identifies this independent modification.
No upstream endorsement is claimed. Trade mark rights are separate.

Prototype: not hardware tested. See the project wiring and ordering notes.
LICENSE.txt and NOTICE.txt are information files, not fabrication layers.
'''

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / FILENAME)
    args = parser.parse_args()
    layers = sorted((ROOT / 'output/gerbers').iterdir())
    assert any(p.suffix == '.gtl' for p in layers)
    assert any(p.suffix == '.gbl' for p in layers)
    assert any(p.suffix == '.drl' for p in layers)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(args.output, 'w', zipfile.ZIP_DEFLATED) as archive:
        for layer in layers:
            archive.write(layer, layer.name)
        archive.writestr('LICENSE.txt', (ROOT / 'LICENSE').read_bytes())
        archive.writestr('NOTICE.txt', NOTICE)
    print(args.output)

if __name__ == '__main__':
    main()
