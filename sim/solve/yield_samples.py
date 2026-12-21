#!/usr/bin/env python3
"""Per-draw samples for `klt yield` (issue #31): rows 2, 3, 4 at their binding cells. Pure stdlib.
SIMULATED, schematic-level, no silicon. Post-processing only: the draws are the mismatch-MC samples
`klt sim` produced at the binding cells (sim/solve/gen_binding_mc.py); nothing is simulated here.

    yield_samples.py build freq.json mc_nominal.json mc_bind.json -o samples.json [--seed S] [--defect D] [--defect-osc OSC]
                           [--pair-by-seed P:V:T[,P:V:T...]]

  freq.json        analyze.py extract of the #8 grid reports (the nominal surfaces / model data)
  mc_nominal.json  analyze.py extract-mc of the #8 nominal-cell MC reports (calibration read for row 4)
  mc_bind.json     analyze.py extract-mc of the binding-cell MC reports (sim/solve/mc/reports)

Conventions (grading choices made here; none relaxes the spec, no limit is edited):
  * `--pair-by-seed sf:1.98:27,...` joins the named bank cells' draws on the per-draw `mismatch_seed`
    (analyze.py extract-mc `mismatch_seeds`) instead of by position: pooled campaigns contribute unequal
    counts per oscillator, so position no longer identifies one draw. A seed absent from any oscillator
    is not a trial; an errored draw is kept as a null. Cells not named keep the positional pairing below.
    Every selector must name a measurement cell the build grades (`pair_cells`); one that does not is
    refused, since it would otherwise pair by position under a provenance claiming a seed join (#440).
  * Draw k pairs the k-th MC sample of every oscillator at the cell. Oscillators are separate simulations, so
    the pairing is arbitrary but each draw is an independent die-set. n = the smallest sample count over the
    oscillators used. A draw missing any needed oscillator reading is NOT imputed: it is reported as a null
    (counted `errored` by klt yield) so the shortfall is visible.
  * Reading noise = the MC sample itself (mismatch) plus counter quantization (analyze.sigma_quant), seeded.
    Estimator weights = per-oscillator sqrt(sigma_quant^2 + sigma_mc_cell^2), sigma_mc_cell the per-cell
    estimate analyze.mc_sigmas already computes from that cell's own samples (not the pooled value
    solve.py uses). A cell is weightable only when that estimate exists -- a zero mismatch sigma counts
    as existing -- so eligibility is the estimate's availability, never a raw slot count: a cell with
    too few usable draws is excluded up front instead of passing selection and failing the weighting
    with a None sigma (#288).
  * Row 3 (V solve, T known, corner unknown): `solve.solve_v` over `solve.VGRID` -- literally the estimator and
    grid solve.row3 grades -- with every model in-sample (the binding cell is the 1.62 V edge, which solve.py
    also treats as in-sample). Sample = V_est - V_true [V].
  * Row 4 (T solve, one-point calibration at 27 C / 1.80 V of the same die, V known): `solve.solve_t` over
    `solve.TGRID` on `solve.tmodel_delta`, the estimator, grid and model solve.row4 grades.
    The calibration read is drawn from the #8 nominal-cell MC of the same corner, independent of the measurement
    draw (a real die would correlate them; independence is conservative). Sample = T_est - T_true [C].
  * Row 2 (corner ID at known V,T, ratio space): `solve.distances`, the whitened distances solve.classify ranks;
    sample = d(nearest wrong centroid) - d(true centroid); > 0 means classified correctly.
    Limit: margin > 0 (strict). One measurement per true corner.
  * A row that uses the configured defect oscillator (default osc_hd) also reports a negative control.
    It adds +DEFECT to ln f of that oscillator on the same draw data and is expected to fail.
    A row that excludes that oscillator reports only the nominal measurement. The control is a
    software-injected defect on the same data, not a second simulation; labelled so. Row 4 injects the
    defect on the measurement draw only and leaves the calibration read nominal (a die that drifted
    after calibration); rows 2 and 3 inject it on the single draw each of them uses. Injecting it on
    both row-4 draws made it cancel in d = rd - cal -- exactly the constant offset the one-point
    calibration removes -- so the control was vacuous (issue #317, spec/decisions/0005).
"""
import json
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import solve as S  # noqa: E402

A = S.A
LIMITS = {"row3": {"min": -0.020, "max": 0.020, "target_yield": 0.99},
          "row4": {"min": -5.0, "max": 5.0, "target_yield": 0.99},
          "row2": {"min": 0.0, "exclusive_min": True, "target_yield": 0.99}}
CELLS = {"row2": (1.98, 27), "row3": ("tt", 1.62, -40), "row4": ("ff", 1.62, 27)}
DEFECT = 0.05
DEFECT_OSC = "osc_hd"   # oscillator carrying the seeded negative-control defect (--defect-osc)
PAIR_CELLS = frozenset()  # (process, vdd, temp_c) cells whose bank draws are joined on mismatch seed (--pair-by-seed)


def cell_samples(mc, osc, p, v, t):
    return mc["samples"].get("%s|%s|%.2f|%d" % (osc, p, v, t), [])


def _cell_sigma(per, osc, p, v, t):
    """The sensitivity analyzer's per-cell mismatch sigma (analyze.mc_sigmas `per` map); None if absent.

    analyze.mc_sigmas skips cells with fewer than three usable draws, so availability of the estimate
    -- not a raw slot count -- is what makes a cell weightable (#288). A zero sigma (no observed
    spread) is a real estimate and counts as available.
    """
    e = per.get(osc, {}).get((p, float(v), int(t)))
    return None if e is None else e[0]


def _join_on_seed(mc, oscs, p, v, t):
    """Per-oscillator reading lists aligned on the draw's mismatch seed (-> {osc: [f or None]}).

    A trial is a seed present in every oscillator's list at the cell, taken in the first oscillator's
    order; its reading in an oscillator is that oscillator's own sample for the seed (None if that
    simulation errored -- kept as a null trial, never imputed). A seed missing from any oscillator is
    not a trial of the bank and enters no trial. A repeated seed within one oscillator is refused.
    """
    key = "%s|%s|%.2f|%d"
    by = {}
    for o in oscs:
        k = key % (o, p, v, t)
        fs, ss = mc["samples"].get(k, []), (mc.get("mismatch_seeds") or {}).get(k)
        if ss is None or len(ss) != len(fs) or any(x is None for x in ss):
            raise SystemExit("--pair-by-seed: %s has no complete mismatch_seed list (re-run analyze.py extract-mc)" % k)
        if len(set(ss)) != len(ss):
            raise SystemExit("--pair-by-seed: %s repeats a mismatch seed" % k)
        by[o] = dict(zip(ss, fs))
    order = [x for x in mc["mismatch_seeds"][key % (oscs[0], p, v, t)] if all(x in by[o] for o in oscs)]
    return {o: [by[o][x] for x in order] for o in oscs}


def draws(tab, mc, oscs, p, v, t, rng, defect=0.0, pair=False):
    """-> (list of {osc: ln f reading} or None per draw k, {osc: weight sigma}, n).

    pair=False: the k-th sample of every oscillator is one draw (the historical convention).
    pair=True: draws are joined on the per-draw mismatch seed (`_join_on_seed`)."""
    sam = _join_on_seed(mc, oscs, p, v, t) if pair and oscs else {o: cell_samples(mc, o, p, v, t) for o in oscs}
    n = min(len(s) for s in sam.values()) if sam else 0
    per, _ = A.mc_sigmas(mc)
    sg = {}
    for o in oscs:
        sm = _cell_sigma(per, o, p, v, t)
        sg[o] = None if sm is None else math.sqrt(A.sigma_quant(tab[(o, p, v, t)]) ** 2 + sm ** 2)
    out = []
    for k in range(n):
        if any(not sam[o][k] for o in oscs):
            out.append(None)
            continue
        rd = {}
        for o in oscs:
            f = sam[o][k]
            rd[o] = math.log(f) + rng.gauss(0, A.sigma_quant(f)) + (defect if o == DEFECT_OSC else 0.0)
        out.append(rd)
    return out, sg, n


def usable(mc, tab, p, v, t):
    per, _ = A.mc_sigmas(mc)
    return [o for o in A.OSCS if _cell_sigma(per, o, p, v, t) is not None
            and tab.get((o, p, v, t))]


def row3_samples(tab, mc, seed, defect=0.0):
    p0, v0, t0 = CELLS["row3"]
    oscs = [o for o in usable(mc, tab, p0, v0, t0)
            if all(tab.get((o, p, v, t0)) for p in A.PROCESS for v in A.VDD)]
    if len(oscs) < 2:
        return None, []
    full = {(o, p): S.vmodel(tab, o, p, t0, None, S.VGRID) for o in oscs for p in A.PROCESS}
    rng = random.Random("%s|y3|%s" % (seed, defect))
    ds, sg, n = draws(tab, mc, oscs, p0, v0, t0, rng, defect, (p0, v0, t0) in PAIR_CELLS)
    out = []
    for rd in ds:
        if rd is None:
            out.append(None)
            continue
        out.append(round(S.solve_v(rd, full, sg, oscs, S.VGRID)[1] - v0, 6))
    return out, oscs


def row4_samples(tab, mc, mc_nom, seed, defect=0.0):
    p0, v0, t0 = CELLS["row4"]
    per_nom, _ = A.mc_sigmas(mc_nom)
    oscs = [o for o in usable(mc, tab, p0, v0, t0)
            if all(tab.get((o, "tt", v, t)) for v in A.VDD for t in A.TEMP)
            and _cell_sigma(per_nom, o, p0, 1.8, 27) is not None]
    if len(oscs) < 2:
        return None, []
    rng = random.Random("%s|y4|%s" % (seed, defect))
    ds, sg, n = draws(tab, mc, oscs, p0, v0, t0, rng, defect, (p0, v0, t0) in PAIR_CELLS)
    # The seeded defect is injected on the measurement draw ONLY and the calibration read stays
    # nominal -- post-calibration drift, the offset a one-point calibration cannot absorb
    # (spec/decisions/0005, issue #317). Injecting it on both draws made it cancel exactly in
    # d = rd - cal, so the row-4 control could not fail. The calibration RNG stream therefore does
    # not depend on the defect; its seed string keeps the literal 0.0 tail so the nominal arm's
    # stream (defect = 0.0) is bit-identical to the pre-0005 recorded runs.
    cs, scal, ncal = draws(tab, mc_nom, oscs, p0, 1.8, 27, random.Random("%s|y4cal|%s" % (seed, 0.0)), 0.0)
    mod = {o: [S.tmodel_delta(tab, o, v0, tt) for tt in S.TGRID] for o in oscs}
    sd = {o: math.sqrt(sg[o] ** 2 + scal[o] ** 2) for o in oscs}
    out = []
    for k, rd in enumerate(ds):
        cal = cs[k % ncal] if ncal else None
        if rd is None or cal is None:
            out.append(None)
            continue
        d = {o: rd[o] - cal[o] for o in oscs}
        out.append(round(S.TGRID[S.solve_t(d, mod, sd, oscs, S.TGRID)] - t0, 4))
    return out, oscs


def row2_samples(tab, mc, seed, defect=0.0):
    v0, t0 = CELLS["row2"]
    per, _ = A.mc_sigmas(mc)
    oscs = [o for o in A.OSCS if all(_cell_sigma(per, o, p, v0, t0) is not None
                                    and tab.get((o, p, v0, t0))
                                    for p in A.PROCESS)]
    if A.BASELINE not in oscs or len(oscs) < 2:
        return None, []
    use = [o for o in oscs if o != A.BASELINE]
    cen = {p: [math.log(tab[(o, p, v0, t0)]) - math.log(tab[(A.BASELINE, p, v0, t0)]) for o in use]
           for p in A.PROCESS}
    out = {}
    for p in A.PROCESS:
        rng = random.Random("%s|y2|%s|%s" % (seed, p, defect))
        ds, sg, n = draws(tab, mc, oscs, p, v0, t0, rng, defect, (p, v0, t0) in PAIR_CELLS)
        w = [math.sqrt(sg[o] ** 2 + sg[A.BASELINE] ** 2) for o in use]
        col = []
        for rd in ds:
            if rd is None:
                col.append(None)
                continue
            x = [rd[o] - rd[A.BASELINE] for o in use]
            dist = S.distances(cen, x, w)
            wrong = min(d for q, d in dist.items() if q != p)
            col.append(round(wrong - dist[p], 6))
        out[p] = col
    return out, oscs


def _engines(mc):
    """'ngspice-46' / 'ngspice-46 and ngspice-47': the engine versions of the input MC reports."""
    vs = sorted({str(e.get("engine_version")) for e in mc.get("environment", [])})
    return " and ".join("ngspice-%s" % v for v in vs) if vs else "ngspice (version not recorded)"


def pair_cells():
    """{row: [measurement cell, ...]}: every cell `--pair-by-seed` may name, from CELLS and A.PROCESS.
    Row 2 grades each process at its cell, rows 3 and 4 their single cell. The row-4 calibration read
    (1.80 V / 27 C) is not a measurement cell and always pairs by position."""
    v2, t2 = CELLS["row2"]
    return {"row2": [(p, v2, t2) for p in A.PROCESS], "row3": [CELLS["row3"]], "row4": [CELLS["row4"]]}


def _selector(cell):
    """A cell as typed on the command line, P:V:T, its voltage unrounded: a typo must stay visible."""
    return "%s:%s:%d" % cell


def build(tab, mc_nom, mc_bind, seed, defect=DEFECT):
    ms, meta = [], {}
    cells = pair_cells()
    supported = {c for cs in cells.values() for c in cs}
    bad = sorted(PAIR_CELLS - supported)
    if bad:
        raise SystemExit("--pair-by-seed: %s names no measurement cell of any row (supported: %s)"
                         % (", ".join(map(_selector, bad)), ", ".join(map(_selector, sorted(supported)))))

    def add_measurement(name, row, unit, samples, control, control_description=None):
        measurement = {"name": name, "spec_row": row, "unit": unit, "samples": samples,
                       "limits": LIMITS["row" + row]}
        if control is not None:
            measurement["negative_control"] = {
                "samples": control,
                "description": control_description or "seeded defect: +%g on ln f of %s" % (defect, DEFECT_OSC)}
        ms.append(measurement)

    r2, o2 = row2_samples(tab, mc_bind, seed)
    meta["row2"] = {"cell": "all 5 corners @ 1.98 V / 27 C", "oscillators": o2}
    if r2:
        controls = row2_samples(tab, mc_bind, seed, defect)[0] if DEFECT_OSC in o2 else {}
        for p in A.PROCESS:
            add_measurement("row2_margin_%s" % p, "2", "whitened d^2 margin", r2[p], controls.get(p))
    r3, o3 = row3_samples(tab, mc_bind, seed)
    meta["row3"] = {"cell": "tt @ 1.62 V / -40 C", "oscillators": o3}
    if r3:
        control = row3_samples(tab, mc_bind, seed, defect)[0] if DEFECT_OSC in o3 else None
        add_measurement("row3_dV", "3", "V", r3, control)
    r4, o4 = row4_samples(tab, mc_bind, mc_nom, seed)
    meta["row4"] = {"cell": "ff @ 1.62 V / 27 C (cal at 1.80 V / 27 C)", "oscillators": o4}
    if r4:
        control = row4_samples(tab, mc_bind, mc_nom, seed, defect)[0] if DEFECT_OSC in o4 else None
        add_measurement("row4_dT", "4", "C", r4, control,
                        "seeded defect: +%g on ln f of %s on the measurement draw only (calibration read nominal)"
                        % (defect, DEFECT_OSC))
    # None means the row lacked eligible oscillators. An empty list means the
    # oscillators had no shared seeds. A nonempty list of nulls still counts as trials.
    trials_by_cell = {cell: r2[cell[0]] if r2 is not None else None for cell in cells["row2"]}
    trials_by_cell[CELLS["row3"]] = r3
    trials_by_cell[CELLS["row4"]] = r4
    joined = {cell for cell in PAIR_CELLS if trials_by_cell[cell]}
    bad = sorted(PAIR_CELLS - joined)
    if bad:
        reasons = []
        for cell in bad:
            reason = "too few eligible oscillators" if trials_by_cell[cell] is None else "no shared mismatch seeds"
            reasons.append("%s (%s)" % (_selector(cell), reason))
        raise SystemExit("--pair-by-seed: cannot join " + ", ".join(reasons))
    prov = {"seed": seed, "rng": "%s mismatch MC via klt sim (fleet); python random for reading noise"
                                 % _engines(mc_bind),
            "corner_matrix": ["tt", "ff", "ss", "sf", "fs"]}
    if joined:
        prov["pairing"] = ("per-draw join on environment mismatch_seed at: "
                           + ", ".join("%s %.2f V / %d C" % c for c in sorted(joined)))
    return {"kind": "SIMULATED", "measurements": ms, "provenance": prov, "cells": meta}


def main(argv):
    a = argv[1:]
    if len(a) < 5 or a[0] != "build":
        sys.exit(__doc__)
    def opt(name, default):
        if name in a:
            i = a.index(name)
            v = a[i + 1]
            del a[i:i + 2]
            return type(default)(v) if default is not None else v
        return default
    global DEFECT_OSC
    out, seed, defect = opt("-o", None), opt("--seed", 20261105), opt("--defect", DEFECT)
    DEFECT_OSC = opt("--defect-osc", DEFECT_OSC)
    global PAIR_CELLS
    PAIR_CELLS = frozenset((c.split(":")[0], float(c.split(":")[1]), int(c.split(":")[2]))
                           for c in opt("--pair-by-seed", "").split(",") if c)
    tab = A.table(json.load(open(a[1]))["rows"])
    doc = build(tab, json.load(open(a[2])), json.load(open(a[3])), seed, defect)
    if out:
        json.dump(doc, open(out, "w"), indent=1)
        open(out, "a").write("\n")
    for m in doc["measurements"]:
        print(m["name"], "n=%d" % len(m["samples"]), "nulls=%d" % sum(x is None for x in m["samples"]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
