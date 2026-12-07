"""Drift checks for the osc_wire shunt-load sizing (issue #26).

layout/gen/mim_cap.py sizes the square sky130_fd_pr__cap_mim_m3_1 plate that replaces the #17
schematic's ideal load from the pinned PDK model's two-term law; layout/gen/osc_wire_load_model.json
transcribes that law's constants. This suite pins the arithmetic to the table's own target and the
transcription to the PDK's own files:
  * the plate side is the grid-nearest root of the law for SPECS's wire load, and no neighbour on the
    5 nm grid is closer;
  * the model value at that side is within 0.1 % of the ideal load (tt corner, nominal geometry);
  * when the pinned PDK (sim/pdk.json) is installed, the transcribed constants equal the values in
    its model and tt corner files. Without the PDK that one check is skipped, never passed silently.
Run: python3 -I layout/gen/test_osc_wire_load.py
"""
import importlib.util
import json
import os
import re
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
MODEL_FILES = (
    "libs.ref/sky130_fd_pr/spice/sky130_fd_pr__cap_mim_m3_1.model.spice",
    "libs.tech/ngspice/r+c/res_typical__cap_typical__lin.spice",
    "libs.tech/ngspice/r+c/res_typical__cap_typical.spice",
    "libs.tech/ngspice/sky130_fd_pr__model__r+c.model.spice",
)


def load(name, rel):
    spec = importlib.util.spec_from_file_location(name, os.path.join(REPO, rel))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


mim = load("mim_cap", "layout/gen/mim_cap.py")
SPECS = load("gen_schematics", "design/osc_bank/gen_schematics.py").SPECS
MODEL = mim.load_model()


def spice_number(text, name):
    """Value of `name = <number><suffix>` in a SPICE parameter block, in the suffix-free unit."""
    m = re.search(r"\b" + re.escape(name) + r"\s*=\s*(-?[\d.]+(?:e-?\d+)?)([a-z]*)", text)
    scale = {"": 1.0, "u": 1e-6, "n": 1e-9, "p": 1e-12, "f": 1e-15, "m": 1e-3, "k": 1e3}[m.group(2)]
    return float(m.group(1)) * scale


def pdk_root():
    with open(os.path.join(REPO, "sim", "pdk.json")) as f:
        pdk = json.load(f)
    return os.path.realpath(os.path.expanduser(os.environ.get(pdk["root_override_env"], pdk["default_root"])))


class LoadSizing(unittest.TestCase):
    def test_side_is_grid_nearest_root_of_model(self):
        target = SPECS["osc_wire"][2]["wire"][1]
        side = mim.plate_side_nm(target, MODEL)
        self.assertEqual(side % mim.GRID_NM, 0)
        a = MODEL["camimc_f_per_um2"]
        b = 4.0 * MODEL["cpmimc_f_per_um"]
        offset = MODEL["m3_dw_um"] + MODEL["tol_m3_um"]
        root = (-b + (b * b + 4.0 * a * target * 1e-15) ** 0.5) / (2.0 * a) - offset    # um, continuous
        self.assertLessEqual(abs(side / 1000.0 - root), mim.GRID_NM / 2000.0)
        for neighbour in (side - mim.GRID_NM, side + mim.GRID_NM):
            self.assertLessEqual(abs(mim.cap_ff(side / 1000.0, MODEL) - target),
                                 abs(mim.cap_ff(neighbour / 1000.0, MODEL) - target))

    def test_model_value_at_drawn_side(self):
        target = SPECS["osc_wire"][2]["wire"][1]
        side = mim.plate_side_nm(target, MODEL)
        self.assertLessEqual(abs(mim.cap_ff(side / 1000.0, MODEL) - target) / target, 1e-3)

    def test_transcription_matches_pinned_pdk(self):
        root = pdk_root()
        files = {rel: os.path.join(root, rel) for rel in MODEL_FILES}
        missing = [rel for rel, path in files.items() if not os.path.isfile(path)]
        if missing:
            self.skipTest("pinned PDK not installed under %s (missing %s)" % (root, ", ".join(missing)))
        text = {}
        for rel, path in files.items():
            with open(path) as f:
                text[rel] = f.read()
        law = text[MODEL_FILES[0]]
        for fragment in (".subckt  sky130_fd_pr__cap_mim_m3_1 c0 c1 w=1 l=1 mf=1",
                         ".param wc = 'w+m3_dw*1e6+tol_m3*1e6'",
                         ".param carea = 'camimc*(wc)*(lc)'",
                         ".param cperim = 'cpmimc*((wc)+(lc))*2'",
                         ".param czero = 'carea + cperim"):
            self.assertIn(fragment, law)
        lin = text[MODEL_FILES[1]]
        self.assertAlmostEqual(MODEL["camimc_f_per_um2"], spice_number(lin, "camimc"))
        self.assertAlmostEqual(MODEL["cpmimc_f_per_um"], spice_number(lin, "cpmimc"))
        self.assertAlmostEqual(MODEL["tol_m3_um"], spice_number(text[MODEL_FILES[2]], "tol_m3") * 1e6)
        self.assertAlmostEqual(MODEL["m3_dw_um"], spice_number(text[MODEL_FILES[3]], "m3_dw") * 1e6)
        self.assertEqual(MODEL["subckt"], "sky130_fd_pr__cap_mim_m3_1")


if __name__ == "__main__":
    unittest.main()
