"""Add a filtered Paula breakout without moving any existing physical feature.

Run with KiCad's system Python: /usr/bin/python3 work/add_paula.py
Modified for Paul Hood on 2026-12-08. GPL-3.0, as the upstream project.
"""
from pathlib import Path
import pcbnew as pcb
from silkscreen_logos import add_logo

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'output'
OUT.mkdir(exist_ok=True)
board = pcb.LoadBoard(str(ROOT / 'work/baseline-refilled.kicad_pcb'))

def point(x, y):
    return pcb.VECTOR2I(pcb.FromMM(x), pcb.FromMM(y))

def text(label, x, y, size=1.0, layer=pcb.F_SilkS, angle=0):
    item = pcb.PCB_TEXT(board)
    item.SetText(label)
    item.SetPosition(point(x, y))
    item.SetTextSize(point(size, size))
    item.SetTextThickness(pcb.FromMM(0.15))
    item.SetLayer(layer)
    item.SetTextAngle(pcb.EDA_ANGLE(angle, pcb.DEGREES_T))
    board.Add(item)
    return item

nets = {'GND': board.FindNet('GND')}
for name in ('PAULA_L', 'PAULA_R'):
    net = pcb.NETINFO_ITEM(board, name)
    board.Add(net)
    nets[name] = net

edge = next(f for f in board.GetFootprints() if f.GetReference() == 'J1')
for number, name in (('3', 'PAULA_L'), ('4', 'PAULA_R')):
    # The original footprint reuses pad numbers 1..36 for BOTH banks.
    # Select the rear / analogue bank by physical position, never by number alone.
    pads = [p for p in edge.Pads() if p.GetNumber() == number and p.GetPosition().x > pcb.FromMM(200)]
    assert len(pads) == 1
    pad = pads[0]
    assert not pad.GetNetname()
    assert abs(pcb.ToMM(pad.GetPosition().x) - 207.04448) < 0.00001
    assert pad.IsOnLayer(pcb.B_Cu if number == '3' else pcb.F_Cu)
    # Give just these two previously unused pads unambiguous logical numbers.
    # This changes no pad shape, position, copper or soldermask geometry.
    pad.SetNumber('A' + number)
    pad.SetNet(nets[name])

header = pcb.FootprintLoad('/usr/share/kicad/footprints/Connector_PinHeader_2.54mm.pretty', 'PinHeader_1x04_P2.54mm_Horizontal')
assert header
header.SetReference('JPAULA1')
header.SetValue('PAULA OUT (R-G-G-L)')
header.SetPosition(point(215.0, 95.0))
header.SetOrientationDegrees(0)
board.Add(header)
header.Reference().SetVisible(False)
header.Value().SetVisible(False)
for pad in header.Pads():
    pad.SetNet(nets[{'1': 'PAULA_R', '2': 'GND', '3': 'GND', '4': 'PAULA_L'}[pad.GetNumber()]])
    pad.SetLocalSolderMaskMargin(pcb.FromMM(0.05))

def route(name, layer, points, width=0.5):
    for a, b in zip(points, points[1:]):
        track = pcb.PCB_TRACK(board)
        track.SetStart(point(*a))
        track.SetEnd(point(*b))
        track.SetWidth(pcb.FromMM(width))
        track.SetLayer(layer)
        track.SetNet(nets[name])
        board.Add(track)

# Short, passive traces in the unused rear corner, away from video clocks.
route('PAULA_R', pcb.F_Cu, [(207.04448, 112.18818), (207.04448, 101.0), (213.04448, 95.0), (215.0, 95.0)])
route('PAULA_L', pcb.B_Cu, [(207.04448, 112.18818), (207.04448, 106.12), (210.54448, 102.62), (215.0, 102.62)])
route('GND', pcb.F_Cu, [(215.0, 97.54), (215.0, 100.08)], 0.75)
for y in (97.54, 100.08):
    route('GND', pcb.F_Cu, [(212.7, y), (215.0, y)], 0.75)
    via = pcb.PCB_VIA(board)
    via.SetPosition(point(212.7, y))
    via.SetWidth(pcb.FromMM(0.8))
    via.SetDrill(pcb.FromMM(0.4))
    via.SetViaType(pcb.VIATYPE_THROUGH)
    via.SetLayerPair(pcb.F_Cu, pcb.B_Cu)
    via.SetNet(nets['GND'])
    board.Add(via)

for y, label in ((95.0, 'R'), (97.54, 'G'), (100.08, 'G'), (102.62, 'L')):
    text(label, 211.0, y, 1.0)
text('PAULA OUT', 208.7, 98.81, 1.1, angle=90)
text('1:R  2:G  3:G  4:L', 224.0, 105.2, 1.0)

# Update the approved silkscreen; all physical components stay put.
for drawing in list(board.GetDrawings()):
    if isinstance(drawing, pcb.PCB_TEXT) and drawing.GetText().startswith('Adapter board for'):
        board.Remove(drawing)
    elif isinstance(drawing, pcb.PCB_TEXT) and 'Denise' in drawing.GetText():
        drawing.SetFont(None)
        drawing.SetBold(False)
        drawing.SetItalic(False)
        drawing.SetTextSize(point(1.2, 1.2))
        drawing.SetTextThickness(pcb.FromMM(0.15))
text('RGBtoHDMI V1.1 + Paula\nBased on work by hoglet67', 223.0, 83.5, 1.0)
add_logo(board, ROOT/'assets/uk-computing.png', 'LOGO_UKC', 104.5, 96.0, 20.0)
add_logo(board, ROOT/'assets/jmc.png', 'LOGO_JMC', 104.5, 62.6, 20.0)
pcb.SaveBoard(str(OUT / 'RGBtoHDMI_V1.1_Paula.kicad_pcb'), board)
print('Saved', OUT / 'RGBtoHDMI_V1.1_Paula.kicad_pcb')
