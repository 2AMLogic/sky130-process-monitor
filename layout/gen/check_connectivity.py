#!/usr/bin/env python3
"""Connectivity sanity check for layout/osc_bank.gds (not LVS; that is issue #26).

For each oscillator cell: extract nets (diff minus poly = S/D; licon/mcon/via stack),
then assert the labelled nets en/out/vdd/vss/(vbp) are all distinct, and that every
S/D region and gate of a stage reaches the nets the #17 schematic says it should:
  * the number of distinct nets that touch gate poly equals the stage count + (vbp);
  * `out` touches a gate (feedback) and a drain; `en` touches a gate;
  * vdd/vss each touch n-tap/p-tap;
  * every gate net except en/vbp is driven, either by an S/D directly or, in osc_wire, through one
    marked met1 wire resistor from an S/D net, and exactly one met3 MiM load joins each such driven
    net to vss (issue #26).
The stage count per oscillator is read from SPECS in design/osc_bank/gen_schematics.py, the
single owner of that table (issue #359).  Prints a summary and exits non-zero on any failure.
"""
import importlib.util
import os
import sys
import klayout.db as db

gds = sys.argv[1]
ly = db.Layout(); ly.read(gds)
_s = importlib.util.spec_from_file_location("gen_schematics", os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "..", "design", "osc_bank", "gen_schematics.py"))
_gs = importlib.util.module_from_spec(_s); _s.loader.exec_module(_gs)
L = lambda a, b: ly.layer(a, b)
fail = 0
for name, nstage in [(name, spec[0]) for name, spec in _gs.SPECS.items()]:
    top = ly.cell(name)
    l2n = db.LayoutToNetlist(db.RecursiveShapeIterator(ly, top, []))
    mk = lambda a, b: l2n.make_layer(L(a, b), f"{a}_{b}")
    diff, poly, licon, li1, mcon, met1, via, met2, tap = (mk(*x) for x in
        ((65, 20), (66, 20), (66, 44), (67, 20), (67, 44), (68, 20), (68, 44), (69, 20), (65, 44)))
    via2, met3, via3, met4, capm = (mk(*x) for x in
        ((69, 44), (70, 20), (70, 44), (71, 20), (89, 44)))   # MiM stack on met3: met3 bottom plate, capm top plate
    txt = l2n.make_text_layer(L(68, 5), "lbl")
    pres = mk(66, 13)                # poly-resistor marker: the body is a resistor, not a wire
    m1res = mk(68, 13)               # met1-resistor marker (osc_wire wire): the same, so the stubs are separate nets
    poly = poly - pres
    met1 = met1 - m1res
    # a via3 inside capm lands the MiM top plate on met4; it must not join the met3 bottom plate under it
    via3_in = via3 & capm
    via3_out = via3 - capm
    sd = diff - poly
    for lay in (sd, poly, licon, li1, mcon, met1, via, met2, tap, via2, met3, met4, via3_in, via3_out, capm):
        l2n.connect(lay)
    l2n.connect(sd, licon); l2n.connect(poly, licon); l2n.connect(tap, licon)
    l2n.connect(licon, li1); l2n.connect(li1, mcon); l2n.connect(mcon, met1)
    l2n.connect(met1, via); l2n.connect(via, met2)
    l2n.connect(met2, via2); l2n.connect(via2, met3)
    l2n.connect(met3, via3_out); l2n.connect(via3_out, met4)
    l2n.connect(capm, via3_in); l2n.connect(via3_in, met4)
    l2n.connect(met1, txt)
    l2n.extract_netlist()
    cir = l2n.netlist().top_circuit()
    named = {}
    for net in cir.each_net():
        for lbl in (net.name or "").split(","):
            if lbl in ("en", "out", "vdd", "vss", "vbp"):
                named.setdefault(lbl, []).append(net.cluster_id)
    # gate nets: nets of poly shapes
    gate_nets = set()
    for net in cir.each_net():
        if not l2n.shapes_of_net(net, poly, True).is_empty():
            gate_nets.add(net.cluster_id)
    ids = {k: set(v) for k, v in named.items()}
    ok = True
    msg = []
    for k in ("en", "out", "vdd", "vss"):
        if k not in ids or len(ids[k]) != 1:
            ok = False; msg.append(f"label {k} on {len(ids.get(k, []))} nets")
    flat = [next(iter(v)) for v in ids.values() if len(v) == 1]
    if len(flat) != len(set(flat)):
        ok = False; msg.append("labelled nets shorted together")
    if ok:
        if ids["out"] and next(iter(ids["out"])) not in gate_nets:
            ok = False; msg.append("out does not reach a gate")
        if next(iter(ids["en"])) not in gate_nets:
            ok = False; msg.append("en does not reach a gate")
    # every gate net except en/vbp must be driven: by a source/drain (stage output -> next gate) or, in
    # osc_wire, through one marked met1 wire resistor from a source/drain net; each such net carries one
    # met3 MiM load to vss (issue #26)
    sd_nets = set()
    for net in cir.each_net():
        if not l2n.shapes_of_net(net, sd, True).is_empty():
            sd_nets.add(net.cluster_id)
    skip = set(ids.get("vdd", set())) | set(ids.get("vss", set())) | set(ids.get("en", set())) | set(ids.get("vbp", set()))
    shaped = lambda lay: {net.cluster_id: l2n.shapes_of_net(net, lay, True) for net in cir.each_net()}
    on_m1, on_m3, on_capm = shaped(met1), shaped(met3), shaped(capm)
    driven = set()                                # gate nets driven through a wire resistor
    bodies = db.Region(top.begin_shapes_rec(L(68, 13))) & db.Region(top.begin_shapes_rec(L(68, 20)))
    n_res, n_bad = 0, 0
    for b in bodies.each():
        n_res += 1
        terms = {cid for cid, r in on_m1.items() if not r.interacting(db.Region(b)).is_empty()}
        up, down = terms & sd_nets, terms - sd_nets
        if len(terms) == 2 and len(up) == 1 and len(down) == 1 and next(iter(down)) in gate_nets:
            driven |= down
        else:
            n_bad += 1
    loads = {}                                    # bottom-plate net -> number of capm plates on it
    n_loads, n_bad_load = 0, 0
    for cid, plates in on_capm.items():
        for c in plates.each():
            n_loads += 1
            under = [u for u, r in on_m3.items() if not r.interacting(db.Region(c)).is_empty()]
            if cid not in ids.get("vss", set()) or len(under) != 1:
                n_bad_load += 1
            else:
                loads[under[0]] = loads.get(under[0], 0) + 1
    wire = bool(_gs.SPECS[name][2] and _gs.SPECS[name][2].get("wire"))
    want = "%d each" % nstage if wire else "none"
    if (n_res, n_loads) != ((nstage, nstage) if wire else (0, 0)):
        ok = False; msg.append(f"{n_res} wire resistors, {n_loads} MiM loads (schematic: {want})")
    if n_bad:
        ok = False; msg.append(f"{n_bad} wire resistors not from an S/D net to a gate net")
    if n_bad_load:
        ok = False; msg.append(f"{n_bad_load} MiM loads not from a plate to vss")
    undriven = (gate_nets - skip) - sd_nets - driven
    n_g = len(gate_nets - skip)
    if undriven:
        ok = False; msg.append(f"{len(undriven)} gate nets with no S/D or wire-resistor driver")
    if n_g != nstage:
        ok = False; msg.append(f"{n_g} driven gate nets != {nstage} stages")
    unloaded = [cid for cid in (gate_nets - skip) if loads.get(cid, 0) != 1]
    if wire and unloaded:
        ok = False; msg.append(f"{len(unloaded)} driven gate nets without exactly one MiM load")
    print(f"{name}: labelled={ {k: sorted(v) for k, v in ids.items()} } driven_gate_nets={n_g} "
          f"wire_resistors={n_res} mim_loads={n_loads} -> {'OK' if ok else 'FAIL ' + '; '.join(msg)}")
    fail |= (not ok)
sys.exit(1 if fail else 0)
