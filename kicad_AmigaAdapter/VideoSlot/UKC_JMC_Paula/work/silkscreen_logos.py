"""Convert the supplied transparent logos to deterministic filled silkscreen.

This is a CAD conversion of their alpha silhouettes. It does not invent artwork.
Raster rectangles are merged vertically to keep the resulting PCB compact.
The optional JMC corner correction follows the supplied square-corner reference.
"""
from PIL import Image
import pcbnew as pcb

def add_logo(board, source, reference, x, y, width_mm, pitch_mm=0.075,
             square_j_top_right=False):
    alpha = Image.open(source).convert('RGBA').getchannel('A')
    box = alpha.getbbox()
    assert box, 'The logo has no visible artwork'
    alpha = alpha.crop(box)
    width = round(width_mm / pitch_mm)
    height = round(alpha.height * width / alpha.width)
    alpha = alpha.resize((width, height), Image.Resampling.LANCZOS)
    pixels = alpha.load()
    active, rectangles = {}, []
    for row in range(height + 1):
        runs = []
        if row < height:
            col = 0
            while col < width:
                if pixels[col, row] < 128:
                    col += 1
                    continue
                start = col
                while col < width and pixels[col, row] >= 128:
                    col += 1
                if col - start >= 2:
                    runs.append((start, col))
        keep = set(runs)
        for run in list(active):
            if run not in keep:
                rectangles.append((run[0], active.pop(run), run[1], row))
        for run in runs:
            active.setdefault(run, row)

    if square_j_top_right:
        # Rev 7: correct the J to the supplied square-corner reference in CAD.
        # Retain the lower J curve and all M/C contours. The first scan row
        # contains only an isolated raised edge artefact in the source image.
        assert (width, height) == (267, 53)
        rectangles = [(left, max(top, 1), right, bottom)
                      for left, top, right, bottom in rectangles if bottom > 1]
        rectangles.append((0, 1, 79, 14))

    footprint = pcb.FOOTPRINT(board)
    footprint.SetReference(reference)
    footprint.SetValue(source.stem)
    footprint.SetAttributes(pcb.FP_BOARD_ONLY | pcb.FP_EXCLUDE_FROM_BOM | pcb.FP_EXCLUDE_FROM_POS_FILES)
    footprint.SetPosition(pcb.VECTOR2I(pcb.FromMM(x), pcb.FromMM(y)))
    footprint.Reference().SetVisible(False)
    footprint.Value().SetVisible(False)
    for left, top, right, bottom in rectangles:
        shape = pcb.PCB_SHAPE(footprint)
        shape.SetShape(pcb.SHAPE_T_RECT)
        shape.SetStart(pcb.VECTOR2I(pcb.FromMM(x + (left - width/2)*pitch_mm), pcb.FromMM(y + (top - height/2)*pitch_mm)))
        shape.SetEnd(pcb.VECTOR2I(pcb.FromMM(x + (right - width/2)*pitch_mm), pcb.FromMM(y + (bottom - height/2)*pitch_mm)))
        shape.SetLayer(pcb.F_SilkS)
        shape.SetFilled(True)
        shape.SetWidth(0)
        footprint.Add(shape)
    board.Add(footprint)
    return {'reference': reference, 'width_mm': width*pitch_mm, 'height_mm': height*pitch_mm, 'rectangles': len(rectangles)}
