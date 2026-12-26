"""Check the osc_subth item-1 LVS report and the geometry of its two divider resistors.

LVS pairs each resistor by connectivity. The schematic gives ideal resistance, while
the layout conversion supplies a placeholder R. Check the extracted terminals and
length/width against the divider geometry sized with the tt PDK model.

The drawn width must also select a sky130_fd_pr__res_high_po variant the pinned PDK
models (issue #208). RES_HIGH_PO_NM lists them, nm -> model-file suffix: each is
libs.ref/sky130_fd_pr/spice/sky130_fd_pr__res_high_po_<suffix>.model.spice with `.param w`
its width in um. The reduced-reference generator that used to reject any other width was
retired with its drift check (issue #463), so this suite carries the check. When the
pinned PDK (sim/pdk.json) is installed, the table is compared with those model files;
without the PDK that one check is skipped, never passed silently.
Run: python3 -I lvs/test_osc_subth_item1.py
"""
import glob
import hashlib
import json
import os
import re
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
SCHEMATIC = os.path.join(REPO, "design", "osc_bank", "osc_subth.spice")
EXTRACT = os.path.join(HERE, "osc_subth.layout.spice")
REQUEST = os.path.join(HERE, "osc_subth.item1.request.json")
REPORT = os.path.join(HERE, "osc_subth.item1.report.json")
DIVIDER = os.path.join(REPO, "layout", "gen", "osc_subth_divider.json")
WORKFLOW = os.path.join(REPO, ".github", "workflows", "signoff.yml")
PDK = os.path.join(REPO, "sim", "pdk.json")
RES_HIGH_PO_NM = {350: "0p35", 690: "0p69", 1410: "1p41", 2850: "2p85", 5730: "5p73"}
RES_HIGH_PO_DIR = os.path.join("libs.ref", "sky130_fd_pr", "spice")
PINS = ("en", "out", "vdd", "vss")
RES_CLASS = "RES"
LAYOUT_DEVICE_MAP = {"res_high_po": {"kind": "resistor", "class": RES_CLASS}}
REFERENCE_DEVICE_MAP = {"sky130_fd_pr__pfet_01v8_lvt": "pfet"}
BULK = {RES_CLASS: "vss"}
LAYOUT_CONVERSION = {"form": "subckt-call", "deck": "sky130", "device_map": LAYOUT_DEVICE_MAP, "deck_options": None}
BULK_DETAILS = {"terminal": "W", "reference_net": "vss", "reference_net_created": False, "devices": 2,
                "layout_terminals": ["A", "B", "W"], "reference_terminals": ["A", "B"]}


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def text(path):
    with open(path) as f:
        return f.read()


def pdk_root():
    """Root of the pinned PDK: its `root_override_env` when set, else its `default_root` (sim/pdk.json)."""
    pdk = json.loads(text(PDK))
    return os.path.realpath(os.path.expanduser(os.environ.get(pdk["root_override_env"], pdk["default_root"])))


def pdk_res_high_po_nm(root):
    """{width nm -> suffix} read from the PDK's sky130_fd_pr__res_high_po_<suffix>.model.spice files."""
    out = {}
    for path in sorted(glob.glob(os.path.join(root, RES_HIGH_PO_DIR, "sky130_fd_pr__res_high_po_*.model.spice"))):
        suffix = re.search(r"res_high_po_(.+)\.model\.spice$", path).group(1)
        w = re.search(r"^\.param\s+w\s*=\s*([\d.]+)", text(path), re.MULTILINE)
        out[round(float(w.group(1)) * 1000)] = suffix
    return out


def pinned_klt():
    return re.search(r"pip install klayout-tools==([\d.]+)", text(WORKFLOW)).group(1)


def poly_resistors(path):
    """Extracted `X<name> a b w res_high_po r=<r> L=<l>U W=<w>U` -> {name: dict(a, b, body, r, l, w)}."""
    out = {}
    for line in text(path).splitlines():
        t = line.split()
        if t and t[0][0] == "X" and t[4] == "res_high_po":
            p = dict(x.split("=") for x in t[5:])
            out[t[0][1:]] = dict(a=t[1], b=t[2], body=t[3], r=float(p["r"]), l=float(p["L"][:-1]), w=float(p["W"][:-1]))
    return out


def cards(path, letter):
    """`<letter><name> n1 n2 ...` cards of a flat netlist -> [(name, first nodes)]."""
    out = []
    for line in text(path).replace("\n+", " ").splitlines():
        t = line.split()
        if t and t[0][0] == letter and not t[0].startswith("X$"):
            out.append((t[0], t[1:]))
    return out


def ideal_resistors(path):
    """Item-1 `R<name> a b <value> m=1` -> {name: dict(a, b, ohms)}; 300k -> 3e5, 1500k -> 1.5e6."""
    scale = {"k": 1e3, "m": 1e6}
    out = {}
    for name, t in cards(path, "R"):
        v = t[2].lower()
        out[name] = dict(a=t[0], b=t[1], ohms=float(v[:-1]) * scale[v[-1]])
    return out


def mos_counts(path):
    out = {"NFET": 0, "PFET": 0}
    for _, t in cards(path, "X"):
        if "nfet" in t[4]:
            out["NFET"] += 1
        elif "pfet" in t[4]:
            out["PFET"] += 1
    return out


def schematic_nets(path):
    nets = set(PINS)
    for letter in "XMR":
        for _, t in cards(path, letter):
            nets.update(t[:4] if letter == "X" else t[:2])
    return nets


class Item1Comparison(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = json.loads(text(REPORT))
        cls.request = json.loads(text(REQUEST))
        cls.extracted = poly_resistors(EXTRACT)
        cls.ideal = ideal_resistors(SCHEMATIC)

    def test_all_devices_and_nets_match(self):
        self.assertEqual(self.report["status"], "match")
        self.assertEqual(self.report["error_count"], 0)
        self.assertEqual(self.report["counts"]["devices"], dict(layout=48, reference=48, matched=48))
        nets = schematic_nets(SCHEMATIC)
        self.assertEqual(len(nets), 34)
        self.assertEqual(self.report["counts"]["nets"], dict(layout=34, reference=34, matched=34))
        pairs = {p["reference"].lower(): p["layout"].lower() for p in self.report["net_correspondence"]}
        self.assertEqual(pairs.keys(), nets)
        for net in (*PINS, "vbp"):
            self.assertEqual(pairs[net], net)

    def test_parameter_coverage(self):
        self.assertEqual(mos_counts(SCHEMATIC), {"NFET": 16, "PFET": 30})
        coverage = {c["class"]: c for c in self.report["device_parameter_coverage"]}
        for cls, n in mos_counts(SCHEMATIC).items():
            mos = coverage[cls]
            self.assertEqual((mos["layout_devices"], mos["reference_devices"], mos["compared"]), (n, n, ["L", "W"]))
        res = coverage[RES_CLASS]
        self.assertEqual((res["layout_devices"], res["reference_devices"], res["compared"]), (2, 2, []))
        self.assertIn({"parameter": "R", "reason": "placeholder_value"}, res["not_compared"])

    def test_only_the_declared_resistor_warnings(self):
        findings = self.report["mismatches"]
        self.assertCountEqual([m["category"] for m in findings],
                              ["device.bulk_reconciled", "device.geometry_not_compared", "device.placeholder_value"])
        for m in findings:
            self.assertEqual((m["severity"], m["device"]["class"]), ("warning", RES_CLASS))
        details = {m["category"]: m["details"] for m in findings}
        self.assertEqual(details["device.bulk_reconciled"], BULK_DETAILS)
        placeholder = details["device.placeholder_value"]
        self.assertEqual(placeholder["placeholder_side"], "layout")
        self.assertEqual(placeholder["layout_values"], [0.0])
        self.assertCountEqual(placeholder["reference_values"], [r["ohms"] for r in self.ideal.values()])

    def test_report_is_bound_to_the_committed_bytes(self):
        env = self.report["environment"]
        self.assertEqual(env["layout_sha256"], sha256(EXTRACT))
        self.assertEqual(env["reference_sha256"], sha256(SCHEMATIC))
        self.assertEqual(self.report["reference"]["path"], "design/osc_bank/osc_subth.spice")
        self.assertEqual(self.report["provenance"]["klt_version"], pinned_klt())
        self.assertEqual(self.report["layout_conversion"], LAYOUT_CONVERSION)
        self.assertEqual(self.report["reference_conversion"]["device_map"], REFERENCE_DEVICE_MAP)
        self.assertEqual(self.report["reference_conversion"]["device_bulk"], BULK)

    def test_request_compares_the_item1_netlist(self):
        ref = self.request["reference"]
        self.assertEqual(ref["netlist"], "../design/osc_bank/osc_subth.spice")
        self.assertEqual(ref["device_bulk"], BULK)
        self.assertEqual(ref["device_map"], REFERENCE_DEVICE_MAP)
        self.assertEqual(self.request["layout"]["device_map"], LAYOUT_DEVICE_MAP)
        self.assertEqual(self.request["layout"]["netlist"], "osc_subth.layout.spice")

    def test_drawn_divider_connectivity_and_geometry(self):
        divider = json.loads(text(DIVIDER))
        self.assertEqual({name: r["ohms"] for name, r in self.ideal.items()}, {"Rb0": 300_000, "Rb1": 1_500_000})
        self.assertEqual(divider["resistors"].keys(), self.ideal.keys())
        self.assertEqual(len(self.extracted), 2)
        for name, ideal in self.ideal.items():
            with self.subTest(resistor=name):
                matching = [r for r in self.extracted.values() if {r["a"], r["b"]} == {ideal["a"], ideal["b"]}]
                self.assertEqual(len(matching), 1, "expected one poly resistor across the schematic terminals")
                resistor = matching[0]
                self.assertEqual(resistor["body"], BULK[RES_CLASS])
                self.assertAlmostEqual(resistor["l"], divider["resistors"][name]["L_um"], delta=0.1)
                self.assertAlmostEqual(resistor["w"], divider["poly_w_nm"] / 1000, places=5)

    def test_divider_width_selects_a_pdk_res_high_po_variant(self):
        divider = json.loads(text(DIVIDER))
        self.assertIn(divider["poly_w_nm"], RES_HIGH_PO_NM,
                      f"poly_w_nm={divider['poly_w_nm']} nm matches no sky130_fd_pr__res_high_po variant "
                      f"(have {sorted(RES_HIGH_PO_NM)} nm)")

    def test_width_table_matches_pinned_pdk(self):
        root = pdk_root()
        variants = pdk_res_high_po_nm(root)
        if not variants:
            self.skipTest(f"pinned PDK not installed under {root} (no sky130_fd_pr__res_high_po_*.model.spice)")
        self.assertEqual(RES_HIGH_PO_NM, variants)


if __name__ == "__main__":
    unittest.main()
