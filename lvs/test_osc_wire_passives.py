"""Topology of the extracted osc_wire wire passives against the item-1 netlist (issue #26).

The committed lvs/osc_wire.layout.spice is `klt extract`'s netlist of the committed stream and
lvs/osc_wire.extract.json binds those bytes to the stream. The item-1 LVS report compares the
extract to design/osc_bank/osc_wire.spice. These tests check the coverage of that comparison:
  * the report is bound to the committed bytes: it names the stream's and the netlist's sha256, and
    counts 31 res_generic_m1 and 31 sky130_fd_pr__model__cap_mim next to the schematic's MOSFETs;
  * the netlist carries one two-terminal res_generic_m1 and one MiM capacitor per schematic wire
    pair; each resistor joins two different nets and each capacitor joins a resistor terminal to vss;
  * resistor geometry is the schematic's wire (W 0.14 um, centreline within 0.02 % of the SPECS length)
    and each load's value is the deck's two-term law at the plate side mim_cap.py derives for the SPECS
    load (layout/gen/osc_wire_load_model.json);
  * the R/C/MOS topology of the extract is isomorphic to the item-1 netlist with the four pins as
    seeds, so every load sits on the node its resistor drives (the next stage's gate, `out` for the
    last one) and every wire resistor joins the driving drain to it.
  * only capacitor C uses the declared 0.8 % tolerance, once for each drawn load.
Nets are matched by partition refinement -- no net names, because the extractor's anonymous $N
numbering is not stable across environments. MOSFET geometry and the capacitor's model value are not
compared here: that is `klt lvs`' job (#26). Run: python3 -I lvs/test_osc_wire_passives.py
"""
import copy
import hashlib
import importlib.util
import json
import os
import re
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
SCHEMATIC = os.path.join(REPO, "design", "osc_bank", "osc_wire.spice")
EXTRACT = os.path.join(HERE, "osc_wire.layout.spice")
REPORT = os.path.join(HERE, "osc_wire.extract.json")
STREAM = os.path.join(REPO, "layout", "osc_bank.gds")
CAP_CLASS = "sky130_fd_pr__model__cap_mim"
PINS = ("en", "out", "vdd", "vss")


def load(name, rel):
    spec = importlib.util.spec_from_file_location(name, os.path.join(REPO, rel))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def capacitor_values(path):
    """Map each SPICE capacitor instance name (without C) to its value in farads."""
    values = {}
    with open(path) as f:
        for line in f:
            if line.startswith("C"):
                name, _, _, value, *_ = line.split()
                values[name[1:]] = float(value[:-1]) * 1e-15 if value.endswith("f") else float(value)
    return values


def wire():
    """(length_um, model, plate_side_um): the osc_wire wire pair from SPECS, the pinned model's law
    and the plate side derived from both -- each from its single owner."""
    table = load("gen_schematics", "design/osc_bank/gen_schematics.py").SPECS["osc_wire"][2]["wire"]
    mim = load("mim_cap", "layout/gen/mim_cap.py")
    return table[0], mim.load_model(), mim.plate_side_nm(table[1], mim.load_model()) / 1000.0


def cards(path):
    """Flat subckt -> (pins, devices); a device is [kind, params, net per role in `roles[kind]`]."""
    roles = {"M": ("d", "g", "s", "b"), "R": ("a", "b"), "C": ("a", "b")}
    with open(path) as f:
        text = f.read().replace("\n+", " ")
    pins, devices = None, []
    for line in text.splitlines():
        t = line.split()
        if not t or t[0].startswith(("*", ".")):
            if t and t[0].lower() == ".subckt":
                pins = t[2:]
            continue
        kind = t[0][1].upper() if t[0][:1].upper() == "X" else t[0][0].upper()   # XM../XR.. subckt calls
        if kind not in roles:
            raise ValueError("unexpected card in " + path + ": " + line)
        n = len(roles[kind])
        devices.append([kind, " ".join(t[n + 1:]), dict(zip(roles[kind], t[1:n + 1]))])
    return pins, devices


def mos_kind(params):
    return "pfet" if "pfet" in params else "nfet"


def relabel(sigs):
    """Map each distinct signature to a fresh integer colour, so colours stay O(1) between rounds."""
    order = sorted(set(sigs.values()))
    return {k: order.index(v) for k, v in sigs.items()}


def refine(net, devices, seeds):
    """Colour nets and devices by partition refinement: an object's colour is its previous colour plus
    the multiset of (neighbour colour, role) over its terminals. A MOSFET's drain and source share one
    role because the extractor may assign them either way round. Returns {net: colour} once every net
    is its own class."""
    ncol = {n: seeds.get(n, "") for n in net}
    dcol = {i: ("M", mos_kind(p)) if k == "M" else (k,) for i, (k, p, _) in enumerate(devices)}
    for _ in range(1000):
        dnew = {i: (dcol[i], tuple(sorted((ncol[name], "d" if r in ("d", "s") else r)
                                          for r, name in nets.items())))
                for i, (kind, _, nets) in enumerate(devices)}
        nnew = {n: (ncol[n], tuple(sorted((dnew[i], "ds" if r in ("d", "s") else r) for i, r in inc)))
                for n, inc in net.items()}
        dcol, ncol = relabel(dnew), relabel(nnew)
        if len(set(ncol.values())) == len(ncol):
            return ncol
    raise AssertionError("colour refinement did not separate every net")


def match(sch, ext, pins):
    """Bijection (net_sch -> net_ext) between two netlists, or a string saying why there is none."""
    seeds = {p: p for p in pins}
    cols = []
    for devices in (sch, ext):
        net = {}
        for i, (kind, _, nets) in enumerate(devices):
            for role, name in nets.items():
                net.setdefault(name, set()).add((i, role))
        cols.append(refine(net, devices, seeds))
    ns, ne = cols
    by = {}
    for n, c in ne.items():
        by.setdefault(c, []).append(n)
    mapping = {}
    for n, c in ns.items():
        if len(by.get(c, [])) != 1:
            return "net %s has %d extract counterparts; refinement left symmetry" % (n, len(by.get(c, [])))
        mapping[n] = by[c][0]
    if len(set(mapping.values())) != len(mapping):
        return "refinement is not injective"

    def sig(kind, params, nets, m):
        if kind == "M":
            return mos_kind(params), tuple(sorted((m[nets["d"]], m[nets["s"]]))), m[nets["g"]], m[nets["b"]]
        return kind, tuple(sorted(m[nets[r]] for r in nets))

    left = {}
    for d in ext:
        left.setdefault(sig(d[0], d[1], d[2], {n: n for n in ne}), []).append(d)
    for kind, params, nets in sch:
        key = sig(kind, params, nets, mapping)
        if not left.get(key):
            return "schematic device %s %s has no extracted counterpart under the net mapping" % (kind, nets)
        left[key].pop()
    if any(left.values()):
        return "extract has devices the schematic lacks"
    return mapping


class ExtractedPassives(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pins, cls.ext = cards(EXTRACT)
        cls.sch_pins, cls.sch = cards(SCHEMATIC)
        cls.n_pairs = sum(k == "R" for k, _, _ in cls.sch)

    def of_kind(self, devices, kind):
        return [d for d in devices if d[0] == kind]

    def test_counts(self):
        self.assertEqual((len(self.of_kind(self.ext, "R")), len(self.of_kind(self.ext, "C"))),
                         (self.n_pairs, self.n_pairs), "expected one wire resistor and one load per schematic pair")
        self.assertTrue(all("res_generic_m1" in p for _, p, _ in self.of_kind(self.ext, "R")), "resistor class")
        self.assertEqual(len(self.of_kind(self.ext, "M")), len(self.of_kind(self.sch, "M")))

    def test_report_is_bound_to_the_committed_stream(self):
        with open(REPORT) as f:
            report = json.load(f)
        self.assertEqual(report["status"], "extracted")
        self.assertEqual(report["provenance"]["input"]["content_hash"], "sha256:" + sha256(STREAM))
        self.assertEqual(report["netlist_sha256"], sha256(EXTRACT))
        mos = {kind: sum(k == "M" and kind in p for k, p, _ in self.sch) for kind in ("nfet", "pfet")}
        self.assertEqual(report["device_counts"], dict(mos, res_generic_m1=self.n_pairs, **{CAP_CLASS: self.n_pairs}))
        for diagnostic in ("unsupported_devices", "unmodelled_poly", "single_terminal_nets", "dead_metal"):
            self.assertEqual(report[diagnostic], [], diagnostic)
        self.assertFalse([w for w in report["warnings"] if "resistor shape ignored" in w], report["warnings"])

    def test_device_geometry(self):
        length, model, side = wire()
        for _, p, _ in self.of_kind(self.ext, "R"):
            l = float(re.search(r" L=([\d.]+)U", p).group(1))
            w = float(re.search(r" W=([\d.]+)U", p).group(1))
            self.assertAlmostEqual(w, 0.14, places=4)
            self.assertLessEqual(abs(l - length) / length, 2e-4, "extracted centreline %s um vs %s um" % (l, length))
        deck_law = model["camimc_f_per_um2"] * side * side + model["cpmimc_f_per_um"] * (side + side) * 2
        for _, p, _ in self.of_kind(self.ext, "C"):
            value = float(p.split()[0])
            self.assertAlmostEqual(value / deck_law, 1.0, places=6, msg="load %s F is not a %s um plate" % (value, side))

    def test_item1_lvs_tolerance_is_used_only_for_the_drawn_loads(self):
        with open(os.path.join(HERE, "osc_wire.item1.report.json")) as f:
            report = json.load(f)
        self.assertEqual(report["status"], "match")
        self.assertEqual(report["error_count"], 0)
        self.assertEqual(report["counts"]["devices"]["matched"], len(self.sch))
        self.assertEqual(report["environment"]["layout_sha256"], sha256(EXTRACT))
        self.assertEqual(report["environment"]["reference_sha256"], sha256(SCHEMATIC))
        self.assertEqual(report["options"]["device_class_pairs"], {CAP_CLASS: "CAP"})
        self.assertEqual(report["options"]["parameter_tolerance"], 0.008)

        # SPICE device names in the report omit the leading C and escape the layout '$'.
        drawn = capacitor_values(EXTRACT)
        targets = capacitor_values(SCHEMATIC)
        tolerated = [m for m in report["mismatches"] if m["category"] == "device.parameter_tolerated"]
        self.assertEqual(len(tolerated), self.n_pairs)
        self.assertCountEqual([m["device"]["layout"].lstrip("\\") for m in tolerated], drawn.keys())
        self.assertCountEqual([m["device"]["reference"] for m in tolerated], targets.keys())
        for m in tolerated:
            device, prop = m["device"], m["property"]
            self.assertEqual((device["class"], prop["name"]), (CAP_CLASS, "c"))
            self.assertAlmostEqual(prop["layout"] / drawn[device["layout"].lstrip("\\")], 1.0)
            self.assertAlmostEqual(prop["reference"] / targets[device["reference"]], 1.0)
            self.assertLessEqual(m["details"]["relative_delta"], 0.008)

    def test_terminals(self):
        for kind, _, nets in self.ext:
            if kind in ("R", "C"):
                self.assertNotEqual(nets["a"], nets["b"], kind + " shorted")
        for _, _, nets in self.of_kind(self.ext, "C"):
            self.assertEqual(sorted(nets.values()).count("vss"), 1, "load not from node to vss: " + str(nets))

    def test_topology_isomorphic_to_item1(self):
        self.assertEqual(self.pins, self.sch_pins)
        mapping = match(self.sch, self.ext, self.pins)
        self.assertIsInstance(mapping, dict, mapping)
        self.assertTrue(all(mapping[p] == p for p in PINS))


class MatcherControls(unittest.TestCase):
    """The matcher on its own: it must accept a renamed, reordered, drain/source-swapped copy of the
    schematic and reject a load or a wire resistor moved to the neighbouring node."""

    @classmethod
    def setUpClass(cls):
        cls.pins, cls.sch = cards(SCHEMATIC)
        anon = sorted({v for k, _, n in cls.sch for v in n.values()} - set(cls.pins))
        cls.rename = dict(zip(anon, ["$%d" % i for i in range(100, 100 + len(anon))]))
        renamed = []
        for i, (kind, params, nets) in enumerate(cls.sch):
            nets = {r: cls.rename.get(v, v) for r, v in nets.items()}
            if kind == "M" and i % 2:
                nets["d"], nets["s"] = nets["s"], nets["d"]
            renamed.append([kind, params.replace("sky130_fd_pr__", ""), nets])
        cls.renamed = renamed[::-1]

    def retarget(self, kind, role, frm, to):
        bad = copy.deepcopy(self.renamed)
        for d in bad:
            if d[0] == kind and d[2][role] == self.rename[frm]:
                d[2][role] = self.rename[to]
        return bad

    def test_accepts_renamed_copy(self):
        mapping = match(self.sch, self.renamed, self.pins)
        self.assertIsInstance(mapping, dict, mapping)
        self.assertEqual([mapping["n%d" % k] for k in range(30)], [self.rename["n%d" % k] for k in range(30)])

    def test_rejects_load_on_neighbouring_node(self):
        self.assertIsInstance(match(self.sch, self.retarget("C", "a", "n7", "n8"), self.pins), str)

    def test_rejects_crossed_wire_resistor(self):
        self.assertIsInstance(match(self.sch, self.retarget("R", "b", "n9", "n10"), self.pins), str)


if __name__ == "__main__":
    unittest.main()
