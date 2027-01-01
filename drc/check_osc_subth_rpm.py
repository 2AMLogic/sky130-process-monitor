"""Check the sky130A.lydrc rpm rules the pinned curated deck omits on the two osc_subth divider resistors.

licon.1 is included because an rpm edge that cuts a head contact leaves an off-size licon outside the resistor.
"""
import argparse

import klayout.db as db


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("gds")
    args = parser.parse_args()

    layout = db.Layout()
    layout.read(args.gds)
    cell = layout.cell("osc_bank")
    if cell is None:
        parser.error("osc_bank is missing from the stream")

    def layer(number, datatype):
        return db.Region(cell.begin_shapes_rec(layout.layer(number, datatype))).merged()

    def um(value):
        return round(value / layout.dbu)

    metric = db.Region.Euclidian
    rpm = layer(86, 20)
    poly = layer(66, 20)
    poly_rs = layer(66, 13)
    licon = layer(66, 44)
    body = poly & poly_rs & layer(94, 20)
    if body.count() != 2:
        parser.error(f"expected 2 resistor bodies in osc_bank, found {body.count()}")

    rules = {
        "rpm.2": rpm.isolated_check(um(0.84), False, metric),
        "rpm.3": rpm.enclosing_check(body, um(0.2), False, metric),
        "rpm.7": rpm.separation_check(poly, um(0.2), False, metric),
        "licon.1": (licon - (poly.interacting(poly_rs) & rpm)).edges().with_length(um(0.17), True),
    }
    for rule, errors in rules.items():
        print(f"{rule}: {errors.count()}")
    return any(not errors.is_empty() for errors in rules.values())


if __name__ == "__main__":
    raise SystemExit(main())
