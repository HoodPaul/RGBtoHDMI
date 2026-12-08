"""Check the original physical features and compare DRC against the baseline."""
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
def pad_geometry(pad):
    return (xy(pad.GetPosition()), xy(pad.GetSize()), xy(pad.GetDrillSize()),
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
    assert k in newfps, ('Moved or removed original footprint', k)
    new = newfps[k]
    assert old.GetOrientationDegrees() == new.GetOrientationDegrees()
    assert old.GetLayer() == new.GetLayer()
    assert old.GetValue() == new.GetValue()
    oldpads = {pad_geometry(pad):pad for pad in old.Pads()}
    newpads = {pad_geometry(pad):pad for pad in new.Pads()}
    assert oldpads.keys() == newpads.keys(), ('Changed original pad geometry', k)
    for g, pad in oldpads.items():
        target = newpads[g]
        if (pad.GetNetname(),pad.GetNumber()) != (target.GetNetname(),target.GetNumber()):
            net_changes.append((k[0],xy(pad.GetPosition()),pad.GetNumber(),pad.GetNetname(),target.GetNumber(),target.GetNetname()))

assert sorted((c[2],c[4],c[5]) for c in net_changes) == [('3','A3','PAULA_L'),('4','A4','PAULA_R')]
assert all(c[0]=='J1' and c[1][0]==p.FromMM(207.04448) and not c[3] for c in net_changes)
oldtracks = Counter(track(t) for t in original.GetTracks())
newtracks = Counter(track(t) for t in modified.GetTracks())
assert not (oldtracks-newtracks), 'Removed or changed original track or via'
oldedges = Counter(shape(d) for d in original.GetDrawings() if isinstance(d,p.PCB_SHAPE) and d.GetLayer()==p.Edge_Cuts)
newedges = Counter(shape(d) for d in modified.GetDrawings() if isinstance(d,p.PCB_SHAPE) and d.GetLayer()==p.Edge_Cuts)
assert oldedges == newedges, 'Changed board outline'
assert original.GetDesignSettings().GetBoardThickness() == modified.GetDesignSettings().GetBoardThickness()
assert sum(1 for _ in modified.GetFootprints()) == len(oldfps)+3

baseline = json.loads((ROOT/'work/baseline-refilled-drc.json').read_text())
result = json.loads((ROOT/'output/modified-drc.json').read_text())
def issue_key(v): return v['type'],tuple(sorted(x['uuid'] for x in v['items']))
oldissues = {issue_key(v) for v in baseline['violations']}
introduced = [v for v in result['violations'] if issue_key(v) not in oldissues]
assert not introduced, introduced
assert not result['unconnected_items']

report = {
 'existing_footprints_preserved': len(oldfps),
 'existing_pads_preserved': sum(len(list(f.Pads())) for f in original.GetFootprints()),
 'existing_tracks_and_vias_preserved': sum(oldtracks.values()),
 'existing_outline_segments_preserved': sum(oldedges.values()),
 'board_thickness_mm': p.ToMM(modified.GetDesignSettings().GetBoardThickness()),
 'only_original_electrical_changes': net_changes,
 'added_footprints': ['JPAULA1', 'LOGO_UKC', 'LOGO_JMC'],
 'added_tracks_and_vias': sum((newtracks-oldtracks).values()),
 'baseline_refilled_drc_issues': len(baseline['violations']),
 'modified_drc_issues': len(result['violations']),
 'new_drc_issues': len(introduced),
 'unconnected_items': len(result['unconnected_items']),
 'drc_by_type': dict(Counter(v['type'] for v in result['violations'])),
 'status': 'PROTOTYPE: existing upstream findings retained; no hardware testing performed'
}
(ROOT/'output/verification.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
