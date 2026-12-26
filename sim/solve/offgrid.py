#!/usr/bin/env python3
"""Off-grid interpolation error of the row 3 / row 4 estimators (issue #462). SIMULATED, schematic-level,
no silicon. Post-processing only: nothing is simulated here.

    offgrid.py OFFGRID_REPORT.json[.gz]... [--json OUT]

The model side is the pinned ten-report input set of the rows 1-4 record (five grid, five nominal-MC
reports); the truth side is the `offgrid_<corner>_*` reports given on the command line. Every report
must be of ONE process corner (tt, ss or ff), which becomes `corner` of the output: the corner is read
from the reports, never assumed. The estimators are solve.py's own (vmodel / solve_v for row 3,
tmodel_delta / solve_t for row 4); no new interpolation method.

Conventions:
  * NOISE-FREE: the simulated frequencies go into the estimators with no noise added, so dV and dT are the
    error from interpolation alone (plus the estimators' own search steps: 2 mV in V, 0.5 C in T). The
    reading-noise sigmas are still used as the least-squares weights, as in the graded procedure; the
    quantization part is taken at the simulated off-grid frequency.
  * Row 3 has a model only at the grid temperatures (quadratic in V, per corner), so it is evaluated only
    at off-grid V and grid T. No T interpolation is added. The corner is unknown to the estimator, as graded.
  * Row 4 is given V and the evaluated die's own 1.80 V / 27 C grid reading of ITS corner as its one-point
    calibration (solve.row4's rule), used for both the calibrated response and its calibration weight, while
    the model stays the tt tensor-product surface. At a non-tt corner the residual therefore combines the
    interpolation error with the corner-model error (how that corner's temperature response departs from
    tt's); nothing here separates the two.
  * The oscillator set of each estimate is solve.py's rule for that estimator, minus any oscillator whose
    off-grid cell did not give a frequency (too few edges). Missing cells are listed, never filled in.
  * The control cell (1.80 V / 27 C) is compared with the same-corner grid report value and takes no part
    in the off-grid dV / dT. It is also fed to the row 4 estimator: its dT is the run-to-run offset of the
    new fleet jobs in C, where the recorded in-sample value is 0.0. An estimate whose oscillator set
    includes an oscillator with a missing or out-of-tolerance control is still computed and recorded, and
    carries `unvalidated: [those oscillators]`; the key is absent when there are none.
  * The truth reports' worker PDK stamp and ngspice build are reported beside the model reports'
    (`environment.consistent`). The fleet image moves on, so a difference there is recorded rather than
    hidden, and the control tolerance alone decides the exit status: 0 clean, 2 otherwise. The JSON is
    written either way. Reports of more than one corner on the command line are refused (exit 1).
  * `recorded` quotes the rows 1-4 record's own errors at the grid points of the same corner for comparison
    (its p99 values are WITH noise); nothing in it is recomputed here. Where that record graded no cell of
    the corner for a row (ss, row 4) the map is empty and the worst value null: no grid baseline exists.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import _siblings  # noqa: E402

A = _siblings.load("sensitivity", "analyze")
S = _siblings.load("solve", "solve")
G = _siblings.load("sensitivity", "gen_requests")

REPORTS = os.path.join(HERE, "..", "sensitivity", "records", "reports")
RECORDED = os.path.join(HERE, "records", "2026-11-05-rows1-4.json")
BANK_ORDER = ("hd", "nmos", "pmos", "wire", "subth")  # the rows 1-4 record's order
GRID_REPORTS = ["grid_osc_%s.json.gz" % o for o in BANK_ORDER]
MC_REPORTS = ["mc_osc_%s.json.gz" % o for o in BANK_ORDER]
CONTROL = G.OFFGRID_CONTROL
POINTS = list(G.OFFGRID_VT)
CONTROL_TOL_LNF = 0.001


def calibration(tab, proc, o):
    """The one-point calibration reading of a die at corner `proc`: its 1.80 V / 27 C grid cell (solve.row4)."""
    return tab.get((o, proc, CONTROL[0], CONTROL[1]))


def row4_bank(tab, mc, proc):
    """Row 4's oscillator set for a die at `proc`: a complete tt surface, a pooled sigma, and the die's own
    calibration cell. Oscillators without one are left out and named by the caller."""
    return [o for o in S.OSCS
            if all(tab.get((o, "tt", vv, tt_)) for vv in S.VDD for tt_ in S.TEMP) and o in mc
            and calibration(tab, proc, o)]


def model_lnf(tab, osc, proc, v, t):
    """(row 3 model, row 4 model) ln f of a `proc` die at (v, t); None where solve.py has no model. Row 4's
    is the die's own calibration reading plus the tt surface's delta (solve.row4's model)."""
    r3 = r4 = None
    if t in S.TEMP and all(tab.get((osc, proc, vv, t)) for vv in S.VDD):
        r3 = S.vmodel(tab, osc, proc, t, None, [v])[0]
    cal = calibration(tab, proc, osc)
    if cal and all(tab.get((osc, "tt", vv, tt_)) for vv in S.VDD for tt_ in S.TEMP):
        r4 = math.log(cal) + S.tmodel_delta(tab, osc, v, t)
    return r3, r4


def row3_point(tab, mc, f, v, t, proc):
    """Noise-free row 3 estimate at off-grid V, grid T, for a die at `proc`. f[osc] = simulated frequency
    or None. The estimator is not told the corner; the `dv_<proc>_known_v` diagnostic is the same search
    with it given, so interpolation is separable from a corner pick."""
    bank = [o for o in S.OSCS if all(tab.get((o, p, vv, t)) for p in S.PROC for vv in S.VDD) and o in mc]
    oscs = [o for o in bank if f.get(o)]
    out = {"oscillators": oscs, "dropped_no_frequency": [o for o in bank if o not in oscs]}
    if len(oscs) < 2:
        return dict(out, gradable=False)
    models = {(o, p): S.vmodel(tab, o, p, t, None, S.VGRID) for o in oscs for p in S.PROC}
    sg = {o: math.sqrt(A.sigma_quant(f[o]) ** 2 + mc[o] ** 2) for o in oscs}
    meas = {o: math.log(f[o]) for o in oscs}
    _, v_est, corner = S.solve_v(meas, models, sg, oscs, S.VGRID)
    i_known = min(range(len(S.VGRID)),
                  key=lambda i: sum(((meas[o] - models[(o, proc)][i]) / sg[o]) ** 2 for o in oscs))
    return dict(out, gradable=True, v_est=v_est, corner_est=corner, dv_v=v_est - v,
                **{"dv_%s_known_v" % proc: S.VGRID[i_known] - v})


def row4_point(tab, mc, f, v, t, proc, bank=None):
    """Noise-free row 4 estimate at (v known, t) for a die at `proc`. f[osc] = simulated frequency or None.
    The die's own calibration reading is used for the calibrated response AND its weight (solve.row4)."""
    bank = row4_bank(tab, mc, proc) if bank is None else bank
    oscs = [o for o in bank if f.get(o)]
    out = {"oscillators": oscs, "dropped_no_frequency": [o for o in bank if o not in oscs]}
    if len(oscs) < 2:
        return dict(out, gradable=False)
    cal = {o: calibration(tab, proc, o) for o in oscs}
    sd = {o: math.sqrt(A.sigma_quant(f[o]) ** 2 + A.sigma_quant(cal[o]) ** 2 + 2 * mc[o] ** 2) for o in oscs}
    mod = {o: [S.tmodel_delta(tab, o, v, tt_) for tt_ in S.TGRID] for o in oscs}
    meas = {o: math.log(f[o]) - math.log(cal[o]) for o in oscs}
    t_est = S.TGRID[S.solve_t(meas, mod, sd, oscs, S.TGRID)]
    return dict(out, gradable=True, t_est=t_est, dt_c=t_est - t)


def single_corner(rows):
    """The one process corner of `rows`; ValueError if the rows mix corners or are empty."""
    procs = sorted({r["process"] for r in rows})
    if len(procs) != 1:
        raise ValueError("the truth reports must be of one process corner, got %s"
                         % (", ".join(procs) if procs else "no rows"))
    return procs[0]


def compare(tab, mc, off_rows, points=POINTS, control=CONTROL, proc="tt"):
    """tab: grid frequency table; mc: pooled sigma(ln f); off_rows: analyze.extract rows of the off-grid runs
    of corner `proc` (rows of any other corner are ignored; main() refuses them before this)."""
    off = {(r["osc"], round(r["vdd"], 2), r["temp_c"]): r for r in off_rows if r["process"] == proc}

    ctrl, f_ctrl = {}, {}
    for o in S.OSCS:
        r = off.get((o, control[0], control[1]))
        ref = calibration(tab, proc, o)
        f_ctrl[o] = r["f_hz"] if r else None
        if r and r["f_hz"] and ref:
            d = math.log(r["f_hz"] / ref)
            ctrl[o] = {"f_new_hz": r["f_hz"], "f_grid_hz": ref, "dlnf": d, "within_tol": abs(d) <= CONTROL_TOL_LNF}
        else:
            ctrl[o] = {"within_tol": False, "why": "no frequency" if not (r and r["f_hz"]) else "no same-corner grid cell"}

    # An estimate that uses an oscillator whose control is missing or out of tolerance is unvalidated:
    # it is still computed and recorded, and flagged with the oscillators that make it so.
    bad = {o for o, c in ctrl.items() if not c["within_tol"]}

    def flag(res):
        hit = [o for o in res.get("oscillators", []) if o in bad]
        return dict(res, unvalidated=hit) if hit else res

    cells, missing, pts = [], [], []
    for v, t in points:
        f = {}
        for o in S.OSCS:
            r = off.get((o, v, t))
            f[o] = r["f_hz"] if r else None
            m3, m4 = model_lnf(tab, o, proc, v, t)
            sim = math.log(f[o]) if f[o] else None
            cells.append({"vdd": v, "temp_c": t, "osc": o, "n_edges": r["n_edges"] if r else 0,
                          "unit_status": r.get("unit_status") if r else "not in the reports",
                          "sim_lnf": sim, "row3_model_lnf": m3, "row4_model_lnf": m4,
                          "row3_err_lnf": None if sim is None or m3 is None else m3 - sim,
                          "row4_err_lnf": None if sim is None or m4 is None else m4 - sim})
            if not f[o]:
                missing.append({"vdd": v, "temp_c": t, "osc": o, "n_edges": r["n_edges"] if r else 0,
                                "unit_status": r.get("unit_status") if r else "not in the reports",
                                "why": "too few edges" if r else "not in the reports"})
        p = {"vdd": v, "temp_c": t, "row4": flag(row4_point(tab, mc, f, v, t, proc))}
        p["row3"] = (flag(row3_point(tab, mc, f, v, t, proc)) if t in S.TEMP and v not in S.VDD
                     else {"gradable": False, "why": "no row 3 model at off-grid T" if t not in S.TEMP
                           else "V is a grid point"})
        pts.append(p)

    def worst(row, key):
        g = [(abs(p[row][key]), "%.2f V %g C" % (p["vdd"], p["temp_c"])) for p in pts if p[row]["gradable"]]
        if not g:
            return {"max_abs": None, "at": None, "points": 0}
        m = max(g)
        return {"max_abs": m[0], "at": m[1], "points": len(g)}

    return {"kind": "SIMULATED", "corner": proc, "noise": "none (noise-free estimates)",
            "control": ctrl, "control_tol_lnf": CONTROL_TOL_LNF,
            "control_all_within_tol": all(c["within_tol"] for c in ctrl.values()),
            "control_row4": flag(row4_point(tab, mc, f_ctrl, control[0], control[1], proc)),
            "cells": cells, "missing_cells": missing,
            "points": pts, "row3_worst_dv_v": worst("row3", "dv_v"), "row4_worst_dt_c": worst("row4", "dt_c"),
            "bounds": {k: list(S.BOUNDS[k]) for k in S.BOUNDS}}


def recorded_reference(proc="tt"):
    """The rows 1-4 record's own errors at the nine grid points of corner `proc`, quoted for comparison.
    A row the record did not grade at that corner (ss, row 4) gives an empty map and a null worst value."""
    with open(RECORDED) as fh:
        rec = json.load(fh)
    r3 = {k: c["systematic_err_v"] for k, c in rec["row3"]["cells"].items() if k.split("|")[1] == proc}
    r4 = {k: c["systematic_err_c"] for k, c in rec["row4"]["cells"].items()
          if k.split("|")[0] == proc and "systematic_err_c" in c}
    return {"source": "sim/solve/records/2026-11-05-rows1-4.json",
            **{"row3_systematic_err_v_%s" % proc: r3},
            **{"row3_worst_systematic_err_v_%s" % proc: max(abs(x) for x in r3.values()) if r3 else None},
            **{"row4_systematic_err_c_%s" % proc: r4},
            **{"row4_worst_systematic_err_c_%s" % proc: max(abs(x) for x in r4.values()) if r4 else None},
            "worst_p99_with_noise": {"row3_abs_err_v": rec["row3"]["worst_p99_abs_err_v"],
                                     "row4_abs_err_c": rec["row4"]["worst_p99_abs_err_c"]}}


def environment_report(model_env, truth_env):
    """The fleet job, worker PDK stamp and ngspice build behind each report, and whether the two sides agree."""
    def one(e):
        return {"oscillator": e["oscillator"], "report": os.path.basename(e["report"]), "job_id": e["job_id"],
                "engine_version": e["engine_version"], "runner_pdk": e["runner_pdk"],
                "runner_ngspice": e["runner_ngspice"]}

    def sig(e):
        return (e["runner_pdk"], tuple(e["runner_ngspice"] or []))

    return {"model": [one(e) for e in model_env], "truth": [one(e) for e in truth_env],
            "consistent": {sig(e) for e in model_env} == {sig(e) for e in truth_env}}


def pinned_model():
    ex = A.extract([os.path.join(REPORTS, n) for n in GRID_REPORTS])
    _, mc = A.mc_sigmas(A.extract_mc([os.path.join(REPORTS, n) for n in MC_REPORTS]))
    return A.table(ex["rows"]), mc, ex["environment"]


def main(argv):
    a = argv[1:]
    out = None
    if "--json" in a:
        i = a.index("--json")
        out = a[i + 1]
        del a[i:i + 2]
    if not a:
        sys.exit(__doc__)
    ex = A.extract(a)
    try:
        proc = single_corner(ex["rows"])
    except ValueError as e:
        sys.exit("offgrid.py: " + str(e))
    tab, mc, menv = pinned_model()
    r = compare(tab, mc, ex["rows"], proc=proc)
    r["model_reports"] = GRID_REPORTS + MC_REPORTS
    r["truth_reports"] = [os.path.basename(p) for p in a]
    r["benches"] = {A._osc_of(rep): rep["netlist"]["path"] for rep in (A._load(p) for p in a)}
    r["environment"] = environment_report(menv, ex["environment"])
    r["recorded"] = recorded_reference(proc)
    clean = r["control_all_within_tol"]
    if out:
        with open(out, "w") as fh:
            json.dump(r, fh, indent=1, sort_keys=True)
            fh.write("\n")
    for o, c in r["control"].items():
        print("control", o, c)
    for p in r["points"]:
        print("%.2f V %6g C" % (p["vdd"], p["temp_c"]), "| row3", p["row3"].get("dv_v"), p["row3"].get("corner_est"),
              p["row3"].get("oscillators"), "| row4", p["row4"].get("dt_c"), p["row4"].get("oscillators"))
    print("row3 worst", r["row3_worst_dv_v"])
    print("row4 worst", r["row4_worst_dt_c"])
    print("missing", r["missing_cells"])
    rec = r["recorded"]
    print("recorded noise-free worst (%s): row3 %s mV, row4 %s C; same environment on both sides: %s"
          % (proc, "n/a" if rec["row3_worst_systematic_err_v_%s" % proc] is None
             else "%.0f" % (1e3 * rec["row3_worst_systematic_err_v_%s" % proc]),
             "n/a" if rec["row4_worst_systematic_err_c_%s" % proc] is None
             else "%.1f" % rec["row4_worst_systematic_err_c_%s" % proc],
             r["environment"]["consistent"]))
    print("CLEAN" if clean else "NOT CLEAN: a control cell is outside the control tolerance")
    return 0 if clean else 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
