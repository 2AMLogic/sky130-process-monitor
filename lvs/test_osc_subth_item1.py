"""What `klt lvs` verifies when the extracted osc_subth is compared with the ORIGINAL item-1 netlist, and the
one thing it does not (issue #26).

lvs/osc_subth.item1.report.json is the pinned-klt output of lvs/osc_subth.item1.request.json: the committed
lvs/osc_subth.layout.spice against design/osc_bank/osc_subth.spice itself, no derived reference
(lvs/README.md, "Item-1 comparisons"). The request reads the extracted res_high_po cards as generic resistors
(`layout.form` + `layout.device_map`) and declares, with `reference.device_bulk`, the body terminal the
schematic's ideal cards do not model. The report is a DIAGNOSTIC, `status: mismatch`: it shows what already
agrees and isolates what does not. This suite pins that shape so it cannot drift into something else unnoticed:
  * the report is bound to the committed bytes -- the layout netlist's and the item-1 netlist's sha256 -- ran
    on the pinned klt, and names the item-1 file as its reference;
  * every MOSFET pairs with L and W compared, and every net off the divider pairs: no finding names a class
    but RES;
  * the two poly resistors pair by position, not by value -- the 269.99 um one with Rb0 (vdd-vbp, 300k), the
    1359.92 um one with Rb1 (vbp-vss, 1500k) -- so each joins the nets its schematic card joins, and the body
    terminal the request asserted is vss on both;
  * the only errors are six `device.property` findings on those two pairs: `r` (the converted layout's 0
    placeholder against the ideal value), `l_um` and `w_um` (drawn geometry an ideal card carries none of).
    That is the gap that keeps this cell from `match` against item 1 (2AMLogic/klayout-tools#9361);
  * the drawn geometry is the owner's 300k / 1.5M implementation (layout/gen/osc_subth_divider.json).
`klt lvs --check --rerun` does not replay this report, because `reference.device_bulk` is not echoed
(2AMLogic/klayout-tools#9362); `klt lvs --check` re-hashes it. Run: python3 -I lvs/test_osc_subth_item1.py
"""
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


def unpaired_reference_nets(report, nets):
    return sorted(nets - {pair["reference"].lower() for pair in report["net_correspondence"]})


def expected_pairs(extracted, ideal):
    """{(layout device, schematic resistor): its card}: each layout resistor with the schematic resistor
    whose ideal value ranks the same way as its drawn length."""
    layout_by_length = sorted(extracted, key=lambda n: extracted[n]["l"])
    ref_by_value = sorted(ideal, key=lambda n: ideal[n]["ohms"])
    return dict(zip(layout_by_length, ref_by_value, strict=True))


def same_findings(seen, want):
    """Whether two `{(layout, reference): {parameter: (layout value, reference value)}}` maps agree, the
    values to 1e-9 relative (the converter's `0.35U` comes back as 0.35000000000000003)."""
    if seen.keys() != want.keys():
        return False

    def close(pair, expected):
        return all(abs(a - b) <= 1e-9 * max(abs(a), abs(b), 1e-12)
                   for a, b in zip(pair, expected, strict=True))

    return all(seen[p].keys() == want[p].keys() and all(close(seen[p][k], want[p][k]) for k in want[p])
               for p in want)


def problems(report, extracted, ideal, nets, mos):
    """Why `report` is not the diagnostic this suite pins; [] when it is."""
    bad = []
    if report["status"] != "mismatch":
        bad.append("status %r: the diagnostic is a mismatch until klt#9361 is resolved" % report["status"])
    devices, nets_c = report["counts"]["devices"], report["counts"]["nets"]
    n_mos = sum(mos.values())
    if devices != {"layout": n_mos + len(ideal), "reference": n_mos + len(ideal), "matched": n_mos}:
        bad.append("device counts %s: every MOSFET pairs, no resistor is missing" % devices)
    if (nets_c["layout"], nets_c["reference"]) != (len(nets), len(nets)):
        bad.append("net counts %s vs %d schematic nets" % (nets_c, len(nets)))
    divider_nets = sorted({r[k] for r in ideal.values() for k in ("a", "b")})
    unpaired = unpaired_reference_nets(report, nets)
    if unpaired != divider_nets:
        bad.append("unpaired nets %s: only the divider's %s may stay unpaired" % (unpaired, divider_nets))
    anchored = sorted(pair["reference"].lower() for pair in report["net_correspondence"] if pair.get("pin"))
    if anchored != sorted(set(PINS) - set(divider_nets)):
        bad.append("anchored pins %s" % anchored)
    classes = {m["device"]["class"] for m in report["mismatches"]}
    if classes != {RES_CLASS}:
        bad.append("findings on classes %s: only %s may carry one" % (sorted(classes), RES_CLASS))
    if report["category_error_counts"] != {"device.property": 3 * len(ideal)}:
        bad.append("error categories %s" % report["category_error_counts"])
    expected = {"device.bulk_reconciled": 1, "device.geometry_not_compared": 1, "device.property": 3 * len(ideal)}
    if report["category_counts"] != expected:
        bad.append("categories %s" % report["category_counts"])
    coverage = {c["class"]: c for c in report["device_parameter_coverage"]}
    for cls, n in mos.items():
        got = coverage.get(cls, {})
        if (got.get("layout_devices"), got.get("reference_devices"), got.get("compared")) != (n, n, ["L", "W"]):
            bad.append("%s coverage %s" % (cls, got))
    bulk = [m.get("details") for m in report["mismatches"] if m["category"] == "device.bulk_reconciled"]
    if bulk != [BULK_DETAILS]:
        bad.append("bulk reconciliation %s" % bulk)
    seen = {}
    for m in report["mismatches"]:
        if m["category"] == "device.property":
            p = m["property"]
            key = (m["device"]["layout"].lstrip("\\$"), m["device"]["reference"])
            seen.setdefault(key, {})[p["name"]] = (p["layout"], p["reference"])
    want = {}
    for layout_name, sch_name in expected_pairs(extracted, ideal).items():
        res, ext = ideal[sch_name], extracted[layout_name]
        key = (layout_name.lstrip("$"), sch_name[1:].upper())
        want[key] = {"r": (0.0, res["ohms"]), "l_um": (ext["l"], 0.0), "w_um": (ext["w"], 0.0)}
    if not same_findings(seen, want):
        bad.append("resistor pairings/findings %s vs %s" % (seen, want))
    for layout_name, sch_name in expected_pairs(extracted, ideal).items():
        ext, res = extracted[layout_name], ideal[sch_name]
        if {ext["a"], ext["b"]} != {res["a"], res["b"]} or ext["body"] != BULK[RES_CLASS]:
            bad.append("%s joins %s, its schematic card joins %s" % (
                layout_name, (ext["a"], ext["b"], ext["body"]), (res["a"], res["b"])))
    return bad


def inputs():
    """(report, extracted resistors, ideal resistors, schematic nets, MOS counts) of the committed files."""
    with open(REPORT) as f:
        report = json.load(f)
    return (report, poly_resistors(EXTRACT), ideal_resistors(SCHEMATIC), schematic_nets(SCHEMATIC),
            mos_counts(SCHEMATIC))


class Item1Diagnostic(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report, cls.extracted, cls.ideal, cls.nets, cls.mos = inputs()
        with open(REQUEST) as f:
            cls.request = json.load(f)
        cls.problems = problems(cls.report, cls.extracted, cls.ideal, cls.nets, cls.mos)

    def test_inputs(self):
        self.assertEqual(sorted(self.ideal), ["Rb0", "Rb1"])
        self.assertEqual(len(self.extracted), 2)
        self.assertEqual(self.mos, {"NFET": 16, "PFET": 30})

    def test_report_is_the_diagnostic(self):
        self.assertEqual(self.problems, [])

    def test_report_is_bound_to_the_committed_bytes(self):
        env = self.report["environment"]
        self.assertEqual(env["layout_sha256"], sha256(EXTRACT))
        self.assertEqual(env["reference_sha256"], sha256(SCHEMATIC))
        self.assertEqual(self.report["reference"]["path"], "design/osc_bank/osc_subth.spice")
        self.assertEqual(self.report["provenance"]["klt_version"], pinned_klt())
        self.assertEqual(self.report["layout_conversion"], LAYOUT_CONVERSION)
        self.assertEqual(self.report["reference_conversion"]["device_map"], REFERENCE_DEVICE_MAP)

    def test_request_compares_the_item1_netlist(self):
        ref = self.request["reference"]
        self.assertEqual(ref["netlist"], "../design/osc_bank/osc_subth.spice")
        self.assertEqual(ref["device_bulk"], BULK)
        self.assertEqual(ref["device_map"], REFERENCE_DEVICE_MAP)
        self.assertEqual(self.request["layout"]["device_map"], LAYOUT_DEVICE_MAP)
        self.assertEqual(self.request["layout"]["netlist"], "osc_subth.layout.spice")

    def test_drawn_geometry_is_the_owner_divider(self):
        divider = json.loads(text(DIVIDER))
        specs = sorted(divider["resistors"].items(), key=lambda kv: kv[1]["L_um"])
        for (layout_name, _), (rb, spec) in zip(expected_pairs(self.extracted, self.ideal).items(), specs, strict=True):
            ext = self.extracted[layout_name]
            self.assertLessEqual(abs(ext["l"] - spec["L_um"]), 0.1,
                                 "%s: %s um vs %s um" % (rb, ext["l"], spec["L_um"]))
            self.assertAlmostEqual(ext["w"], divider["poly_w_nm"] / 1000.0, places=5)


class ShapeControls(unittest.TestCase):
    """The checker on its own: each mutation of the committed report must be named."""

    def mutated(self, change):
        report, extracted, ideal, nets, mos = inputs()
        change(report)
        return problems(report, extracted, ideal, nets, mos)

    def test_accepts_unmutated(self):
        self.assertEqual(self.mutated(lambda r: None), [])

    def test_rejects_a_match_claim(self):
        bad = self.mutated(lambda r: r.__setitem__("status", "match"))
        self.assertTrue(any("status 'match'" in b for b in bad), bad)

    def test_rejects_swapped_pairing(self):
        def swap(r):
            props = [m for m in r["mismatches"] if m["category"] == "device.property"]
            a, b = props[0]["device"]["reference"], props[3]["device"]["reference"]
            for m in props[:3]:
                m["device"]["reference"] = b
            for m in props[3:]:
                m["device"]["reference"] = a
        bad = self.mutated(swap)
        self.assertTrue(any("resistor pairings" in b for b in bad), bad)

    def test_rejects_a_mos_finding(self):
        def add(r):
            finding = {"category": "device.property", "severity": "error",
                       "device": {"layout": "\\$1", "reference": "MP1", "class": "NFET"},
                       "property": {"name": "w", "layout": 0.42, "reference": 0.84}}
            r["mismatches"].append(finding)
            r["category_error_counts"]["device.property"] += 1
            r["category_counts"]["device.property"] += 1
        bad = self.mutated(add)
        self.assertTrue(any("findings on classes" in b for b in bad), bad)

    def test_rejects_a_dropped_resistor_finding(self):
        def drop(r):
            keep = [m for m in r["mismatches"] if not (m["category"] == "device.property"
                                                       and m["property"]["name"] == "r"
                                                       and m["device"]["reference"] == "B0")]
            r["mismatches"][:] = keep
            r["category_error_counts"]["device.property"] -= 1
            r["category_counts"]["device.property"] -= 1
        bad = self.mutated(drop)
        self.assertTrue(any("resistor pairings/findings" in b for b in bad), bad)

    def test_rejects_a_wrong_bulk_tie(self):
        def retie(r):
            bulk = [m for m in r["mismatches"] if m["category"] == "device.bulk_reconciled"]
            bulk[0]["details"]["reference_net"] = "vdd"
        bad = self.mutated(retie)
        self.assertTrue(any("bulk reconciliation" in b for b in bad), bad)

    def test_rejects_an_unpaired_signal_net(self):
        def unpair(r):
            r["net_correspondence"][:] = [p for p in r["net_correspondence"] if p["reference"] != "N0"]
            r["counts"]["nets"]["matched"] -= 1
        bad = self.mutated(unpair)
        self.assertTrue(any("unpaired nets" in b for b in bad), bad)


if __name__ == "__main__":
    unittest.main()
