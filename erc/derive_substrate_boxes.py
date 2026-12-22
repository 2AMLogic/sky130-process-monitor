"""Generate the osc_hd ERC spec with the enclosing bank's substrate in row coordinates."""

import argparse
import json
from decimal import Decimal
from pathlib import Path

import klayout.db as kdb


ERC = Path(__file__).resolve().parent
HD_SPEC = ERC / "osc_hd.erc.json"


def substrate_boxes():
    layout = kdb.Layout()
    layout.read(str(ERC.parent / "layout/osc_bank.gds"))
    bank = layout.cell("osc_bank")
    rows = [inst for inst in bank.each_inst() if inst.cell.name == "osc_hd"]
    if len(rows) != 1 or rows[0].size() != 1 or rows[0].is_complex():
        raise ValueError("expected one orthogonally placed osc_hd in osc_bank")
    row = rows[0]

    layer = layout.find_layer(64, 20)
    if layer is None:
        raise ValueError("missing n-well layer 64/20")
    nwells = kdb.Region(bank.begin_shapes_rec(layer)).merged()
    substrate = kdb.Region(bank.bbox()) - nwells
    # Select whole connected components; clipping to the row would sever the
    # path around its n-well that this assertion is intended to represent.
    selected = substrate.overlapping(kdb.Region(row.bbox()))
    local = selected.transformed(row.trans.inverted())
    if local.is_empty():
        raise ValueError("no bank substrate overlaps osc_hd")

    dbu_um = Decimal(str(layout.dbu))
    boxes = []
    for shape in local.decompose_trapezoids(kdb.Polygon.TD_htrapezoids).each():
        if not shape.polygon.is_box():
            raise ValueError("bank substrate cannot be represented exactly by rectangles")
        box = shape.bbox()
        coordinates = (box.left, box.bottom, box.right, box.top)
        boxes.append([float(dbu_um * coord) for coord in coordinates])
    return sorted(boxes, key=lambda box: (box[1], box[0], box[3], box[2]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare with the committed spec")
    args = parser.parse_args()

    spec = json.loads((ERC / "osc_bank.erc.json").read_text())
    (tie,) = (entry for entry in spec["ties"] if entry["name"] == "psub_tap")
    if tie.pop("well_complement_of") != ["64/20"] or tie["well_layer"] is not None:
        raise ValueError("expected psub_tap to use the substrate complement of 64/20")
    tie["well_boxes"] = substrate_boxes()
    if args.check:
        if json.loads(HD_SPEC.read_text()) != spec:
            parser.exit(
                1, "Stale osc_hd ERC spec. Regenerate with:\n"
                "  python erc/derive_substrate_boxes.py > erc/osc_hd.erc.json\n",
            )
    else:
        print(json.dumps(spec, indent=2))


if __name__ == "__main__":
    main()
