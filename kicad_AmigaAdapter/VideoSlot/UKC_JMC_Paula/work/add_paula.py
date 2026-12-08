"""Add a filtered Paula breakout and the requested button/silkscreen updates.

Run with KiCad's system Python: /usr/bin/python3 work/add_paula.py
Modified for Paul on 2026-12-08. GPL-3.0, as the upstream project.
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

# Rev 4: align the two button pad rows, preserving the right connector.
left_button = next(f for f in board.GetFootprints() if f.GetReference() == 'JButton2')
right_button = next(f for f in board.GetFootprints() if f.GetReference() == 'JButton1')
old_signal = next(p for p in left_button.Pads() if p.GetNumber() == '2').GetPosition()
old_signal = pcb.VECTOR2I(old_signal.x, old_signal.y)
delta_y = min(p.GetPosition().y for p in right_button.Pads()) - min(p.GetPosition().y for p in left_button.Pads())
assert delta_y == pcb.FromMM(0.86868)
left_button.Move(pcb.VECTOR2I(0, delta_y))
new_signal = next(p for p in left_button.Pads() if p.GetNumber() == '2').GetPosition()
attached = [t for t in board.GetTracks() if not isinstance(t, pcb.PCB_VIA) and (t.GetStart() == old_signal or t.GetEnd() == old_signal)]
assert len(attached) == 1
old_stub = attached[0]
anchor = old_stub.GetEnd() if old_stub.GetStart() == old_signal else old_stub.GetStart()
assert anchor == point(122.9614, 66.7512)
stub_net, stub_width, stub_layer = old_stub.GetNet(), old_stub.GetWidth(), old_stub.GetLayer()
board.Remove(old_stub)
bend = pcb.VECTOR2I(anchor.x - delta_y, new_signal.y)
for a, b in ((new_signal, bend), (bend, anchor)):
    segment = pcb.PCB_TRACK(board)
    segment.SetStart(a)
    segment.SetEnd(b)
    segment.SetWidth(stub_width)
    segment.SetLayer(stub_layer)
    segment.SetNet(stub_net)
    board.Add(segment)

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
header.SetValue('Paula Audio (R-G-G-L)')
# Rev 6: turn the connector about the centre of its existing four-hole row.
# Pin 1 moves to the bottom, retaining its Right-channel assignment.
header.SetPosition(point(215.0, 102.62))
header.SetOrientationDegrees(180)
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
route('PAULA_R', pcb.F_Cu, [(207.04448, 112.18818), (207.04448, 106.12), (210.54448, 102.62), (215.0, 102.62)])
route('PAULA_L', pcb.B_Cu, [(207.04448, 112.18818), (207.04448, 101.0), (213.04448, 95.0), (215.0, 95.0)])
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

for y, label in ((95.0, 'L'), (97.54, 'G'), (100.08, 'G'), (102.62, 'R')):
    text(label, 218.0, y, 1.0, angle=270)
text('Audio', 220.3, 98.81, 1.1, angle=270)

# Update the approved silkscreen; only the left button footprint moves.
right_button_label = next(d for d in board.GetDrawings() if isinstance(d, pcb.PCB_TEXT) and d.GetText() == 'Button' and d.GetPosition().x > pcb.FromMM(150))
for drawing in list(board.GetDrawings()):
    if isinstance(drawing, pcb.PCB_TEXT) and drawing.GetText().startswith('Adapter board for'):
        board.Remove(drawing)
    elif isinstance(drawing, pcb.PCB_TEXT) and 'Denise' in drawing.GetText():
        drawing.SetFont(None)
        drawing.SetBold(False)
        drawing.SetItalic(False)
        drawing.SetTextSize(point(1.2, 1.2))
        drawing.SetTextThickness(pcb.FromMM(0.15))
    elif isinstance(drawing, pcb.PCB_TEXT) and drawing.GetText().startswith('RPi'):
        drawing.SetFont(None)
        drawing.SetBold(False)
        drawing.SetItalic(False)
        drawing.SetTextSize(point(1.0, 1.0))
        drawing.SetTextThickness(pcb.FromMM(0.15))
    elif isinstance(drawing, pcb.PCB_TEXT) and drawing.GetText() == 'Button' and drawing.GetPosition().x < pcb.FromMM(150):
        drawing.SetPosition(pcb.VECTOR2I(drawing.GetPosition().x, right_button_label.GetPosition().y))
u2 = next(f for f in board.GetFootprints() if f.GetReference() == 'U2')
u3 = next(f for f in board.GetFootprints() if f.GetReference() == 'U3')
u3.Reference().SetPosition(pcb.VECTOR2I(u3.Reference().GetPosition().x, u2.Reference().GetPosition().y))
text('RGBtoHDMI V1.1 + Paula\nBased on work by hoglet67', 168.5, 62.5, 1.0)
add_logo(board, ROOT/'assets/uk-computing.png', 'LOGO_UKC', 104.5, 96.0, 20.0)
add_logo(board, ROOT/'assets/jmc.png', 'LOGO_JMC', 104.5, 62.6, 20.0,
         square_j_top_right=True)
# Set equal 2 mm gaps from the true outline centre lines to the printed ink.
jmc = next(f for f in board.GetFootprints() if f.GetReference() == 'LOGO_JMC')
jmc_shapes = [s for s in jmc.GraphicalItems() if isinstance(s, pcb.PCB_SHAPE)]
edges = [s for s in board.GetDrawings()
         if isinstance(s, pcb.PCB_SHAPE) and s.GetLayer() == pcb.Edge_Cuts]
edge_left = min(min(s.GetStart().x, s.GetEnd().x) for s in edges)
edge_top = min(min(s.GetStart().y, s.GetEnd().y) for s in edges)
ink_left = min(s.GetStart().x for s in jmc_shapes)
ink_top = min(s.GetStart().y for s in jmc_shapes)
jmc.Move(pcb.VECTOR2I(edge_left + pcb.FromMM(2.0) - ink_left,
                      edge_top + pcb.FromMM(2.0) - ink_top))
pcb.SaveBoard(str(OUT / 'RGBtoHDMI_V1.1_Paula.kicad_pcb'), board)
print('Saved', OUT / 'RGBtoHDMI_V1.1_Paula.kicad_pcb')
