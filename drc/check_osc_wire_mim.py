"""Check the eight sky130A_mr.drc CAPM rules on the drawn osc_wire cell."""
import argparse

import klayout.db as db


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("gds")
    args = parser.parse_args()

    layout = db.Layout()
    layout.read(args.gds)
    cell = layout.cell("osc_wire")
    if cell is None:
        parser.error("osc_wire is missing from the stream")

    def layer(number, datatype):
        shapes = db.Region(cell.begin_shapes_rec(layout.layer(number, datatype)))
        if shapes.is_empty():
            parser.error(f"osc_wire has no shapes on {number}/{datatype}")
        return shapes

    def um(value):
        return round(value / layout.dbu)

    capm = layer(89, 44)
    m3 = layer(70, 20)
    via3 = layer(70, 44)
    bottom = (capm & m3).sized(um(0.14))
    rules = {
        "capm.1": capm.width_check(um(1.0)),
        "capm.2a": capm.space_check(um(0.84)),
        "capm.2b": bottom.isolated_check(um(1.2)).polygons() - m3,
        "capm.2b_a": m3.not_interacting(bottom).separation_check(bottom, um(1.2)),
        "capm.3": m3.enclosing_check(capm, um(0.14)),
        "capm.4": capm.enclosing_check(via3, um(0.14)),
        "capm.5": capm.separation_check(via3, um(0.14)),
        "capm.11": m3.not_interacting(capm).separation_check(capm, um(0.5)),
    }
    for rule, errors in rules.items():
        print(f"{rule}: {errors.count()}")
    return any(not errors.is_empty() for errors in rules.values())


if __name__ == "__main__":
    raise SystemExit(main())
