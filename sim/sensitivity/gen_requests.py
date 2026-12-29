#!/usr/bin/env python3
"""Write the `klt sim` request JSONs for the sensitivity bench (deterministic; re-run to regenerate).

    python3 -I sim/sensitivity/gen_requests.py

Per oscillator: requests/grid_<osc>.json  (5 corners x 3 V x 3 T = the 45-cell box, spec "PVT corner box")
                requests/mc_<osc>.json    (mismatch Monte Carlo, nominal 1.80 V/27 C cell, 5 corners x N samples;
                                           off-nominal cells are requests/mc_offnom_*.json)
Frequency is read from the rising-edge crossing times of v(out) at mid-rail (`crossings`), so
the start-up skip and cycle count are chosen in analyze.py, not frozen into a .meas card.
Submit with: klt sim --batch-set sim/sensitivity/requests/grid_*.json -o <dir> --report-out ...
(multi-unit => batch fleet; never hand-launch ngspice for these).
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OSCS = {
    # name: (tran "tstep tstop", n_crossings cap). Windows sized from the single tt records in
    # measurements/osc_bank_records.jsonl with ~8-10x margin for ss / 1.62 V / low-T slowdowns.
    "osc_hd": ("10p 300n", 400),
    "osc_nmos": ("20p 800n", 400),
    "osc_pmos": ("50p 2.5u", 400),
    "osc_wire": ("50p 2.5u", 400),
    "osc_subth": ("20n 2m", 400),
}
# The corner box lives once, in sim/corner_box.json (beside sim/pdk.json): these are the lists written
# into every grid_*.json request, and sim/sensitivity/analyze.py indexes the returned table with the
# same file, so the grid and its index cannot drift apart.
with open(os.path.join(HERE, "..", "corner_box.json")) as _f:
    _BOX = json.load(_f)
PROCESS, VDD, TEMP = _BOX["process"], _BOX["vdd"], _BOX["temp_c"]
# mismatch Monte Carlo cells. Issue #8 step 5 asks for five corners x {1.80 V/27 C, 1.62 V/125 C,
# 1.98 V/-40 C}; per-unit wall time on the fleet is ~45 s whatever the window (model load), so 750 units
# per oscillator do not fit a session. Scoped (host rule: scope, land, file the remainder) to the
# nominal cell; the two off-nominal cells are the follow-up issue named in the record.
MC_VT = [(1.80, 27)]
# shorter MC windows, sized from the grid minimum f per oscillator with >=2x margin (records/ grid table)
MC_TRAN = {"osc_hd": "20p 100n", "osc_nmos": "40p 250n", "osc_pmos": "100p 600n", "osc_wire": "100p 500n"}
MC_N = 50
MC_SEED = 20261105


def base(osc, tran, cap):
    return {
        "netlist": "../osc/tb_%s.spice" % osc,
        "engine": "ngspice",
        "models": {"pdk": "sky130A", "lib": "libs.tech/ngspice/sky130.lib.spice"},
        "analysis": {"kind": "tran", "args": tran},
        "measurements": [{
            "name": "t_rise",
            "unit": "s",
            "crossings": {"signal": "v(out)", "level": {"frac_of": "vdd", "fraction": 0.5},
                          "edge": "rise", "max": cap},
        }],
        "options": {"timeout_s": 3000, "retry_on_convergence_error": True}, "batch": {"job_ceiling_check": "warn"},
        "backend": "batch",
    }


def mc_request(osc, tran, cap, cells, n, seed=MC_SEED, timeout_s=None):
    """One mismatch-MC request on explicit (process, vdd, temperature_c) cells.

    The monte_carlo settings (seed, vary="mismatch", mismatch_scale=1, seed_scope="point") and the
    corners.units shape are defined here once; every MC generator (sim/solve/gen_binding_mc.py
    imports this module) builds its requests through this helper, because sim/solve/solve.py pools
    one sigma(ln f) across all the request sets — pooling is only valid if every set was drawn
    under identical mismatch settings.
    """
    r = base(osc, tran, cap)
    if timeout_s is not None:
        r["options"]["timeout_s"] = timeout_s
    r["corners"] = {"units": [
        {"process": p, "temperature_c": t, "supply_v": {"vdd": v}}
        for p, v, t in cells]}
    # mismatch_scale=1 writes `.param mc_mm_switch=1` after the .lib (nominal sigma), per the spec.
    r["monte_carlo"] = {"n": n, "seed": seed, "vary": "mismatch", "mismatch_scale": 1,
                        "seed_scope": "point"}
    return r


def grid(osc, tran, cap):
    r = base(osc, tran, cap)
    r["corners"] = {
        "process": PROCESS,
        "supply_v": {"vdd": VDD},
        "temperature_c": TEMP,
    }
    return r


# osc_subth costs 50-420 s per unit (kHz-scale period), so its MC is scoped to fit a session
# (host rule: scope the run, land it, file the remainder): 20 samples and its own window/timeout.
# The (V,T) cell is MC_VT for every oscillator.
MC_OVERRIDE = {"osc_subth": {"tran": "10n 500u", "n": 20, "timeout_s": 300}}


def mc(osc, tran, cap):
    ov = MC_OVERRIDE.get(osc, {})
    tran = ov.get("tran", MC_TRAN.get(osc, tran))
    n = ov.get("n", MC_N)
    cells = [(p, v, t) for p in PROCESS for (v, t) in MC_VT]
    return mc_request(osc, tran, cap, cells, n, timeout_s=ov.get("timeout_s"))


# Off-nominal MC (issue #48): the 1.62 V/125 C and 1.98 V/-40 C cells, 5 corners each. 500 units per
# oscillator did not fit a session on the fleet (~45 s/unit model load), so n is scoped per oscillator
# (stated in the record). osc_subth gets one request per cell because the cold cell needs a longer window.
OFFNOM_VT = [(1.62, 125), (1.98, -40)]
OFFNOM_N = {"osc_hd": 30, "osc_nmos": 20, "osc_pmos": 30, "osc_wire": 30, "osc_subth": 10}
OFFNOM_SUBTH = {(1.62, 125): ("10n 500u", 300), (1.98, -40): ("10n 2m", 900)}


def mc_offnom(osc, tran, cap, vt_cells=OFFNOM_VT, subth_cell=None):
    """Same request shape as mc() (same seed, mismatch_scale=1) on the off-nominal (V,T) cells."""
    tran = MC_TRAN.get(osc, tran)
    n = OFFNOM_N[osc]
    timeout_s = None  # base()'s default stands (so base() stays the only place that number lives)
    if osc == "osc_subth":
        tran, timeout_s = OFFNOM_SUBTH[subth_cell]
        vt_cells = [subth_cell]
    cells = [(p, v, t) for p in PROCESS for (v, t) in vt_cells]
    return mc_request(osc, tran, cap, cells, n, timeout_s=timeout_s)


# Step-refined osc_hd (issue #54): the 20 ps (MC) / 10 ps (grid) tran step biases osc_hd and locks the
# ff period to the step grid (records/2026-11-05-mc-offnom-partial.md section 1). These requests cap the
# max step at 5 ps ("tstep tstop tstart tmax"), keep the coarse windows, n and seed, and are written
# under NEW names (*_5p.json); the coarse requests are never rewritten with these.
HD_5P_GRID_TRAN = "5p 300n 0 5p"
HD_5P_MC_TRAN = "5p 100n 0 5p"


def hd_5p_requests():
    """name -> request for the three step-refined osc_hd runs (same corners/units/n/seed as the coarse ones)."""
    cap = OSCS["osc_hd"][1]
    g = grid("osc_hd", HD_5P_GRID_TRAN, cap)
    m = mc("osc_hd", "", cap)
    m["analysis"]["args"] = HD_5P_MC_TRAN
    o = mc_offnom("osc_hd", "", cap)
    o["analysis"]["args"] = HD_5P_MC_TRAN
    return {"grid_osc_hd_5p.json": g, "mc_osc_hd_5p.json": m, "mc_offnom_osc_hd_5p.json": o}


# Cold-cell completion (issue #48): the 1.98 V/-40 C sf grid cells for osc_subth / osc_wire were missing from
# the 2026-11-05 grid (sf osc_subth shows <2.5 kHz, i.e. fewer than 5 cycles in 2 ms; osc_wire hit
# `timestep too small`), and the sf osc_subth MC samples were all lost to the 2 ms window. These are new
# requests under new names; the existing requests are never rewritten with these.
COLD = (1.98, -40)
COLD_SF_SUBTH_TRAN = "10n 10m"
COLD_SF_WIRE_TRAN = "50p 2.5u 0 20p"  # tmax capped at 20 ps (the 2.5u grid request used the default step)


def cold_sf_requests():
    """name -> request for the sf cold-cell grid points (osc_subth, osc_wire) and the osc_subth sf cold MC."""
    v, t = COLD
    unit = [{"process": "sf", "temperature_c": t, "supply_v": {"vdd": v}}]
    g_sub = base("osc_subth", COLD_SF_SUBTH_TRAN, OSCS["osc_subth"][1])
    g_sub["options"]["timeout_s"] = 3480  # fleet whole-job ceiling is 3600 s
    g_sub["corners"] = {"units": unit}
    g_wire = base("osc_wire", COLD_SF_WIRE_TRAN, OSCS["osc_wire"][1])
    g_wire["corners"] = {"units": unit}
    m_sub = mc_offnom("osc_subth", "", OSCS["osc_subth"][1], subth_cell=COLD)
    m_sub["analysis"]["args"] = COLD_SF_SUBTH_TRAN
    m_sub["options"]["timeout_s"] = 3480  # fleet whole-job ceiling is 3600 s
    m_sub["corners"] = {"units": unit}
    return {"grid_osc_subth_sf_cold.json": g_sub, "grid_osc_wire_sf_cold.json": g_wire,
            "mc_offnom_osc_subth_sf_1.98V_-40C.json": m_sub}


# Cold-cell completion, second round (issue #277): the four osc_subth cells the 2 ms grid window
# could not resolve (ss/{1.62,1.80} V, sf/{1.62,1.80} V, all -40 C). Windows are sized from the #44
# 2 ms edge-spacing runs (records in sim/subthreshold/README.md: ss 1.80 V ~3.0 kHz, ss 1.62 V
# ~1.25 kHz, sf 1.80 V one edge at 1.94 ms, sf 1.62 V no edge in 2 ms) with >=2x margin over the
# "first edge + 8 periods" the analyze.py estimator needs (9 rising edges); the sf 1.62 V cell
# gets the longest window because its period is the longest unknown. The max step (the tran first
# arg caps ngspice's internal step) is set per window so every job is ~1M internal steps:
# grid_osc_subth_sf_cold measured ~1.2 us/step on the fleet (2 ms at 20 ns = 100k steps, 117 s),
# so ~1M steps lands near 1200 s, inside the 3480 s per-unit timeout with ~2.9x margin -- a flat
# 10 ns step would need 4M/8M steps at the two sf windows and hit the fleet's 3600 s whole-job
# ceiling. The coarsest step (80 ns) still samples the slowest expected period (>=1 ms) more than
# 12,000 times, so edge-time quantisation stays <= 0.008 % of one period. New names; nothing is
# rewritten.
COLD2_SUBTH = [
    # (process, vdd, tran "tstep tstop", why this window)
    ("ss", 1.80, "10n 10m"),   # ~328 us period: 9 edges by ~3 ms; 10 ms >= 3x margin (the sf_cold shape)
    ("ss", 1.62, "20n 20m"),   # ~800 us period: 9 edges by ~7.2 ms; 20 ms ~ 2.8x margin
    ("sf", 1.80, "40n 40m"),   # one edge at 1.94 ms in 2 ms; period ~2-3 ms by the sf 1.98 V fill scaled
    ("sf", 1.62, "80n 80m"),   # no edge in 2 ms; longest unknown, may still record no oscillation
]


def cold2_subth_requests():
    """name -> single-cell osc_subth grid request per still-missing cold cell (issue #277)."""
    out = {}
    for p, v, tran in COLD2_SUBTH:
        r = base("osc_subth", tran, OSCS["osc_subth"][1])
        r["options"]["timeout_s"] = 3480  # fleet whole-job ceiling is 3600 s
        r["corners"] = {"units": [
            {"process": p, "temperature_c": -40, "supply_v": {"vdd": v}}]}
        out["grid_osc_subth_%s_%gV_-40C.json" % (p, v)] = r
    return out


# The sf / 1.62 V / -40 C run above starts with a six-edge burst (177 ns spacing, then a 1.18 ms gap)
# before the ring settles; analyze.py's fixed SKIP_EDGES=3 leaves three burst edges in the mean and
# reads ~8 % high. This re-run of the same cell (same window end and max step) starts saving at 2 ms,
# so only settled edges reach the estimator. New name; the burst run is kept as evidence.
COLD2_SETTLED_TRAN = "80n 80m 2m"  # "tstep tstop tstart"


def cold2_settled_requests():
    """name -> request for the settled-window re-run of the osc_subth sf / 1.62 V / -40 C cell."""
    r = cold2_subth_requests()["grid_osc_subth_sf_1.62V_-40C.json"]
    r["analysis"]["args"] = COLD2_SETTLED_TRAN
    return {"grid_osc_subth_sf_1.62V_-40C_settled.json": r}


# Off-grid truth points (issue #462): mid-interval (V,T) points BETWEEN the grid cells the row 3 / row 4
# estimators are built from, nominal (no Monte Carlo), same tran settings and window as the coarse
# grid_<osc>.json reports the model is built from (so a step-size difference is not read as interpolation
# error). Written under NEW names, deliberately not matching the `grid_*` glob of the recorded reproduce lines.
# Corners: tt first; ss and ff were added after the tt interpolation error proved visible against both
# budgets (2026-12-25-offgrid-tt.md section 6). Each corner's request carries the 12 points and the control.
V_MID = [round((a + b) / 2, 3) for a, b in zip(VDD, VDD[1:])]     # 1.71, 1.89 V
T_MID = [(a + b) / 2 for a, b in zip(TEMP, TEMP[1:])]             # -6.5, 76 C
OFFGRID_CONTROL = (VDD[1], TEMP[1])                               # one grid cell, re-run as the control
OFFGRID_VT = ([(v, t) for v in V_MID for t in T_MID]             # cell centres
              + [(VDD[1], t) for t in T_MID]                     # 1.80 V line, T only
              + [(v, t) for v in V_MID for t in TEMP])           # off-grid V at grid T (row 3)
OFFGRID_CORNERS = ("tt", "ss", "ff")


def offgrid_requests():
    """name -> request for the off-grid points plus the control cell, one request per (corner, oscillator)."""
    out = {}
    for proc in OFFGRID_CORNERS:
        for osc, (tran, cap) in OSCS.items():
            r = base(osc, tran, cap)
            r["corners"] = {"units": [{"process": proc, "temperature_c": t, "supply_v": {"vdd": v}}
                                      for v, t in OFFGRID_VT + [OFFGRID_CONTROL]]}
            out["offgrid_%s_%s.json" % (proc, osc)] = r
    return out


def all_requests():
    """name -> request for the full generated set (47 files; the hand-written probe_*.json are not ours)."""
    out = {}
    out.update(hd_5p_requests())
    out.update(cold_sf_requests())
    out.update(cold2_subth_requests())
    out.update(cold2_settled_requests())
    out.update(offgrid_requests())
    for osc, (tran, cap) in OSCS.items():
        out["grid_%s.json" % osc] = grid(osc, tran, cap)
        out["mc_%s.json" % osc] = mc(osc, tran, cap)
        # off-nominal MC requests (issue #48)
        if osc == "osc_subth":
            for cell in OFFNOM_VT:
                out["mc_offnom_%s_%gV_%dC.json" % (osc, cell[0], cell[1])] = mc_offnom(osc, tran, cap, subth_cell=cell)
        else:
            out["mc_offnom_%s.json" % osc] = mc_offnom(osc, tran, cap)
    return out


def write_requests(d):
    """Write the generated request set into directory `d` (created if needed)."""
    os.makedirs(d, exist_ok=True)
    for name, req in all_requests().items():
        with open(os.path.join(d, name), "w") as f:
            f.write(json.dumps(req, indent=2) + "\n")


if __name__ == "__main__":
    write_requests(os.path.join(HERE, "requests"))
