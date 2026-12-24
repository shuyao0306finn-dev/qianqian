"""Generate one conditional replacement MG90S slot after the actual sample result is selected."""
from argparse import ArgumentParser
import json
from pathlib import Path
import shutil
import tempfile

import cadquery as cq

from OCP.BRepTools import BRepTools

HERE = Path(__file__).resolve().parent


def generate(width_clearance, length_clearance, prefix, destination):
    width = 12.27 + 2 * width_clearance
    length = 22.72 + 2 * length_clearance
    if min(width_clearance, length_clearance) < 0 or width > 16 or length > 34:
        raise ValueError('Candidate exceeds the envelope of the existing 20×38×4 reference coupon')
    frame = cq.Workplane('XY').box(20, 38, 4, centered=(True, True, False))
    slot = cq.Workplane('XY').box(width, length, 6).translate((0, 0, 2))
    model = frame.cut(slot).val()
    step, stl = (destination / f'{prefix}.{suffix}' for suffix in ('step', 'stl'))
    cq.exporters.export(model, str(step))
    read = cq.importers.importStep(str(step)).val()
    bounds = read.BoundingBox()
    planes = [face for face in read.Faces() if face.geomType() == 'PLANE']
    measured = []
    for axis, size, outer in [('x', width, 20), ('y', length, 38)]:
        locs = sorted({round(getattr(face.Center(), axis), 6) for face in planes
                       if abs(getattr(face.BoundingBox(), f'{axis}len')) < 1e-6
                       and abs(getattr(face.Center(), axis)) < outer/2 - 1e-6})
        assert len(locs) == 2 and abs(locs[1] - locs[0] - size) < 1e-5
        measured.append(locs[1] - locs[0])
    expected_volume = (20*38-width*length)*4
    assert read.isValid() and len(read.Solids()) == 1
    assert abs(read.Volume()-expected_volume) < 1e-5
    BRepTools.Clean_s(read.wrapped)
    cq.exporters.export(read, str(stl), tolerance=.01, angularTolerance=.1)
    return dict(units='mm', step_valid=True, solid_count=1, bbox_mm=[bounds.xlen,bounds.ylen,bounds.zlen],
                slot_mm=measured, per_side_mm=[width_clearance,length_clearance], volume_mm3=read.Volume(),
                approval='candidate; review STL and slicer before printing')


def main():
    parser = ArgumentParser(description='Retain the 20×38×4 sample, change only width/length clearances.')
    parser.add_argument('--self-check', action='store_true', help='Rebuild the known three fits privately, then remove temporary outputs.')
    parser.add_argument('--width-clearance', type=float)
    parser.add_argument('--length-clearance', type=float)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(dir=HERE) as tmp:
        destination = Path(tmp)
        if args.self_check:
            print(json.dumps([generate(gap, gap, f'G{i:02d}', destination) for i, gap in [(2,.2),(3,.3),(4,.4)]],indent=2))
            return
        if args.width_clearance is None or args.length_clearance is None:
            parser.error('Pass two per-side clearances selected from actual results, or --self-check.')
        name = f'G复验_每侧宽{args.width_clearance:g}_长{args.length_clearance:g}_待审核'
        folders = HERE/'候选待审_禁止直接混入首盘'
        folders.mkdir(exist_ok=True)
        output = folders/name
        output.mkdir(exist_ok=False)
        report = generate(args.width_clearance,args.length_clearance,'G复验',destination)
        for suffix in ('step','stl'):
            shutil.copyfile(destination/f'G复验.{suffix}',output/f'{name}.{suffix}')
        (output/'读回.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
        print(json.dumps(report,ensure_ascii=False,indent=2))


if __name__ == '__main__':
    main()

