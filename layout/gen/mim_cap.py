"""Size the osc_wire shunt loads: a square sky130_fd_pr__cap_mim_m3_1 plate for an ideal-C target.

The #17 schematic loads every osc_wire node with an ideal capacitor to vss (the fF half of the osc_wire
wire pair in SPECS, design/osc_bank/gen_schematics.py). The drawn replacement is a MiM plate whose
drawn side w (um) meets that target through the pinned PDK model's two-term law at the tt corner
(constants and their provenance: layout/gen/osc_wire_load_model.json):

    c(w) = camimc * wc * wc + cpmimc * (wc + wc) * 2,      wc = w + m3_dw + tol_m3

w is the positive root of that quadratic in wc, snapped to the 5 nm manufacturing grid
(met3.ongrid.1). Stdlib only, so layout/gen/test_osc_wire_load.py loads it without klayout; so does
gen_osc_bank.py, by path. Nothing here is measured: the law is the model's, not silicon's.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
GRID_NM = 5


def load_model(path=None):
    with open(path or os.path.join(HERE, "osc_wire_load_model.json")) as f:
        return json.load(f)


def cap_ff(side_um, model):
    """Model capacitance (fF) of one square plate of drawn side `side_um` at the tt corner."""
    wc = side_um + model["m3_dw_um"] + model["tol_m3_um"]
    return 1e15 * (model["camimc_f_per_um2"] * wc * wc + model["cpmimc_f_per_um"] * (wc + wc) * 2)


def plate_side_nm(target_ff, model, grid_nm=GRID_NM):
    """Drawn side (nm, a multiple of `grid_nm`) of the square plate whose model capacitance is
    nearest `target_ff` (fF)."""
    a = model["camimc_f_per_um2"]
    b = 4.0 * model["cpmimc_f_per_um"]
    wc = (-b + (b * b + 4.0 * a * target_ff * 1e-15) ** 0.5) / (2.0 * a)
    w_um = wc - model["m3_dw_um"] - model["tol_m3_um"]
    return round(w_um * 1000.0 / grid_nm) * grid_nm
