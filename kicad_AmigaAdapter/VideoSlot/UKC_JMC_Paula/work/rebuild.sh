#!/bin/sh
# Rebuild the prototype with KiCad 10.0.8 and its pcbnew Python module.
set -eu
project_dir=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
cd "$project_dir"
mkdir -p output/gerbers
/usr/bin/python3 - <<'PY'
import pcbnew as p
board = p.LoadBoard('original/videoslotadapter.kicad_pcb')
p.SaveBoard('work/baseline-refilled.kicad_pcb', board)
PY
kicad-cli pcb drc --refill-zones --save-board --format json --output work/baseline-refilled-drc.json work/baseline-refilled.kicad_pcb
/usr/bin/python3 work/add_paula.py
kicad-cli pcb drc --refill-zones --save-board --format json --output output/modified-drc.json output/RGBtoHDMI_V1.1_Paula.kicad_pcb
/usr/bin/python3 work/verify_layout.py
kicad-cli pcb export gerbers --layers F.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,F.Paste,B.Paste,Edge.Cuts --subtract-soldermask --output output/gerbers/ output/RGBtoHDMI_V1.1_Paula.kicad_pcb
kicad-cli pcb export drill --format excellon --excellon-units mm --excellon-separate-th --generate-report --report-path output/drill-report.txt --output output/gerbers/ output/RGBtoHDMI_V1.1_Paula.kicad_pcb
python3 work/package_gerbers.py
printf '%s\n' 'Finished. See docs/technical-notes.md for the retained upstream DRC findings.'
