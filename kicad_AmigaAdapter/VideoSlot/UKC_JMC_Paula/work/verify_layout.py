"""Check the approved button move and retained layout against the baseline."""
from pathlib import Path
from collections import Counter
import json, pcbnew as p

ROOT = Path(__file__).resolve().parents[1]
original = p.LoadBoard(str(ROOT/'original/videoslotadapter.kicad_pcb'))
modified = p.LoadBoard(str(ROOT/'output/RGBtoHDMI_V1.1_Paula.kicad_pcb'))

def xy(v): return v.x, v.y
def shape(s):
    return s.GetShape(), xy(s.GetStart()), xy(s.GetEnd()), s.GetWidth(), s.GetLayer()
def footprint_key(f): return f.GetReference(), xy(f.GetPosition())
def pad_geometry(pad, shifted_y=0):
    position = (pad.GetPosition().x, pad.GetPosition().y - shifted_y)
    return (position, xy(pad.GetSize()), xy(pad.GetDrillSize()),
            pad.GetShape(), pad.GetDrillShape(), pad.GetAttribute(),
            pad.GetOrientationDegrees(), pad.GetLayerSet().FmtBin(),
            pad.GetLocalSolderMaskMargin(), pad.GetLocalClearance())
def track(t):
    via = isinstance(t, p.PCB_VIA)
    return (via, xy(t.GetStart()), xy(t.GetEnd()), t.GetLayerSet().FmtBin(),
            t.GetWidth(p.F_Cu) if via else t.GetWidth(),
            t.GetDrillValue() if via else None, t.GetNetname())

oldfps = {footprint_key(f):f for f in original.GetFootprints()}
newfps = {footprint_key(f):f for f in modified.GetFootprints()}
net_changes = []
for k, old in oldfps.items():
    shifted_y = p.FromMM(0.86868) if k[0] == 'JButton2' else 0
    expected_key = (k[0], (k[1][0], k[1][1] + shifted_y))
    assert expected_key in newfps, ('Unexpected footprint move or removal', k)
    new = newfps[expected_key]
    assert old.GetOrientationDegrees() == new.GetOrientationDegrees()
    assert old.GetLayer() == new.GetLayer()
    assert old.GetValue() == new.GetValue()
    oldpads = {pad_geometry(pad):pad for pad in old.Pads()}
    newpads = {pad_geometry(pad, shifted_y):pad for pad in new.Pads()}
    assert oldpads.keys() == newpads.keys(), ('Changed original pad geometry', k)
    for g, pad in oldpads.items():
        target = newpads[g]
        if (pad.GetNetname(),pad.GetNumber()) != (target.GetNetname(),target.GetNumber()):
            net_changes.append((k[0],xy(pad.GetPosition()),pad.GetNumber(),pad.GetNetname(),target.GetNumber(),target.GetNetname()))

assert sorted((c[2],c[4],c[5]) for c in net_changes) == [('3','A3','PAULA_L'),('4','A4','PAULA_R')]
assert all(c[0]=='J1' and c[1][0]==p.FromMM(207.04448) and not c[3] for c in net_changes)
oldtracks = Counter(track(t) for t in original.GetTracks())
newtracks = Counter(track(t) for t in modified.GetTracks())
stub_points = {(p.FromMM(119.2911),p.FromMM(66.7512)), (p.FromMM(122.9614),p.FromMM(66.7512))}
old_stubs = [t for t in original.GetTracks() if not isinstance(t,p.PCB_VIA) and {xy(t.GetStart()),xy(t.GetEnd())} == stub_points]
assert len(old_stubs) == 1
assert oldtracks-newtracks == Counter([track(old_stubs[0])]), 'Unexpected original track change'
left = next(f for f in modified.GetFootprints() if f.GetReference() == 'JButton2')
right = next(f for f in modified.GetFootprints() if f.GetReference() == 'JButton1')
assert sorted(pad.GetPosition().y for pad in left.Pads()) == sorted(pad.GetPosition().y for pad in right.Pads())
oldedges = Counter(shape(d) for d in original.GetDrawings() if isinstance(d,p.PCB_SHAPE) and d.GetLayer()==p.Edge_Cuts)
newedges = Counter(shape(d) for d in modified.GetDrawings() if isinstance(d,p.PCB_SHAPE) and d.GetLayer()==p.Edge_Cuts)
assert oldedges == newedges, 'Changed board outline'
assert original.GetDesignSettings().GetBoardThickness() == modified.GetDesignSettings().GetBoardThickness()
assert sum(1 for _ in modified.GetFootprints()) == len(oldfps)+3

baseline = json.loads((ROOT/'work/baseline-refilled-drc.json').read_text())
result = json.loads((ROOT/'output/modified-drc.json').read_text())
def issue_key(v):
    # Legacy drawing UUIDs can change when the original board is upgraded.
    # Match the actual finding, item descriptions and exact positions instead.
    # A missing library warning is independent of a footprint's position.
    return (v['type'], v['severity'], v['description'],
            tuple(sorted((x['description'],
                          () if v['type'] == 'lib_footprint_issues'
                          else (x['pos']['x'], x['pos']['y']))
                         for x in v['items'])))
oldissues = Counter(issue_key(v) for v in baseline['violations'])
additional = Counter(issue_key(v) for v in result['violations']) - oldissues
introduced = [v for v in result['violations'] if issue_key(v) in additional]
assert not introduced, introduced
assert not result['unconnected_items']

title = [d for d in modified.GetDrawings()
         if isinstance(d, p.PCB_TEXT) and d.GetText().startswith('RGBtoHDMI')]
assert len(title) == 1
assert title[0].GetText() == 'RGBtoHDMI + Audio\nBased on work by hoglet67'
assert title[0].GetLayer() == p.F_SilkS
assert xy(title[0].GetPosition()) == (p.FromMM(168.5), p.FromMM(62.5))

header = next(f for f in modified.GetFootprints() if f.GetReference() == 'JPAULA1')
assert header.GetOrientationDegrees() % 360 == 180
expected_audio = {
    '1': ('PAULA_R', 102.62), '2': ('GND', 100.08),
    '3': ('GND', 97.54), '4': ('PAULA_L', 95.0),
}
for pad in header.Pads():
    net, y = expected_audio[pad.GetNumber()]
    assert pad.GetNetname() == net
    assert xy(pad.GetPosition()) == (p.FromMM(215.0), p.FromMM(y))
audio_caption = [d for d in modified.GetDrawings()
                 if isinstance(d, p.PCB_TEXT) and d.GetText() == 'Audio']
assert len(audio_caption) == 1
assert audio_caption[0].GetTextAngle().AsDegrees() % 360 == 270
assert not any(isinstance(d, p.PCB_TEXT) and d.GetText() == 'Paula Audio'
               for d in modified.GetDrawings())
for number, (net, y) in expected_audio.items():
    label = {'PAULA_R': 'R', 'PAULA_L': 'L', 'GND': 'G'}[net]
    assert any(isinstance(d, p.PCB_TEXT) and d.GetText() == label
               and xy(d.GetPosition()) == (p.FromMM(218.0), p.FromMM(y))
               and d.GetTextAngle().AsDegrees() % 360 == 270
               for d in modified.GetDrawings())

jmc = next(f for f in modified.GetFootprints() if f.GetReference() == 'LOGO_JMC')
assert not list(jmc.Pads())
jmc_shapes = [s for s in jmc.GraphicalItems() if isinstance(s, p.PCB_SHAPE)]
assert all(s.GetLayer() == p.F_SilkS for s in jmc_shapes)
ink_left = min(s.GetStart().x for s in jmc_shapes)
ink_top = min(s.GetStart().y for s in jmc_shapes)
edges = [s for s in modified.GetDrawings()
         if isinstance(s, p.PCB_SHAPE) and s.GetLayer() == p.Edge_Cuts]
edge_left = min(min(s.GetStart().x, s.GetEnd().x) for s in edges)
edge_top = min(min(s.GetStart().y, s.GetEnd().y) for s in edges)
assert ink_left - edge_left == ink_top - edge_top == p.FromMM(2.0)
assert any(xy(s.GetStart()) == (ink_left, ink_top)
           and xy(s.GetEnd()) == (ink_left + p.FromMM(5.925),
                                  ink_top + p.FromMM(0.975))
           and s.IsSolidFill() for s in jmc_shapes), 'J top corner is not square'

report = {
 'existing_footprints_with_fixed_position': len(oldfps)-1,
 'existing_pads_with_fixed_position': sum(len(list(f.Pads())) for f in original.GetFootprints())-2,
 'existing_tracks_and_vias_preserved': sum((oldtracks & newtracks).values()),
 'approved_button_move': {'reference':'JButton2','down_mm':0.86868,'pad_rows_align_with':'JButton1','replacement_signal_track_segments':2},
 'existing_outline_segments_preserved': sum(oldedges.values()),
 'board_thickness_mm': p.ToMM(modified.GetDesignSettings().GetBoardThickness()),
 'only_original_electrical_changes': net_changes,
 'added_footprints': ['JPAULA1', 'LOGO_UKC', 'LOGO_JMC'],
 'added_tracks_and_vias': sum((newtracks-oldtracks).values()),
 'baseline_refilled_drc_issues': len(baseline['violations']),
 'modified_drc_issues': len(result['violations']),
 'new_drc_issues': len(introduced),
 'unconnected_items': len(result['unconnected_items']),
 'top_silkscreen': {'title': 'RGBtoHDMI + Audio',
                    'credit': 'Based on work by hoglet67',
                    'position_mm': [168.5, 62.5]},
 'audio_header': {
     'rotation_deg': 180, 'points': 'left', 'caption': 'Audio',
     'pad_row_x_mm': 215.0, 'centre_y_mm': 98.81,
     'top_to_bottom': 'L G G R', 'square_pin_1': 'bottom, Right',
     'pinout': {n: {'net': net, 'y_mm': y} for n, (net, y) in expected_audio.items()},
 },
 'jmc_logo': {
     'j_top_right_corner': 'square',
     'printed_left_gap_mm': p.ToMM(ink_left - edge_left),
     'printed_top_gap_mm': p.ToMM(ink_top - edge_top),
     'printed_top_left_mm': [p.ToMM(ink_left), p.ToMM(ink_top)],
     'front_silkscreen_only': True,
 },
 'drc_by_type': dict(Counter(v['type'] for v in result['violations'])),
 'status': 'PROTOTYPE: existing upstream findings retained; no hardware testing performed'
}
(ROOT/'output/verification.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
