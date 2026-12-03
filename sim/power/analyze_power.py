#!/usr/bin/env python3
"""Row 7 (active and idle power) grading from `klt sim` reports (issue #29). Pure stdlib. SIMULATED.

    analyze_power.py extract REPORT.json[.gz]... -o power_table.json
    analyze_power.py grade power_table.json [--json OUT]

Scope, stated with every verdict: the OSCILLATOR BANK ONLY. The counter has no SPICE-level netlist, so COUNTER
POWER IS NOT COVERED; the spec's "one oscillator plus counter" active figure is therefore not graded in full
and no counter number is folded into any pass/fail here.
  * Active: one oscillator enabled, P = VDD * |mean supply current| (second half of the tran window; the
    averaging window is not an integer number of cycles, error <= 1 cycle / cycles in the window). A cell
    whose ring did not run long enough for a frequency is MISSING, never graded; gradability is the #8 rule
    read from sensitivity/analyze.py (MIN_EDGES below), not a second threshold stated here.
    Binding = the largest P over all oscillators and cells (worst oscillator, worst cell).
  * Idle: enable tied to vss, op analysis. Bank idle = SUM over the five oscillators at a cell (all gated
    off). Graded only where all five are present; partial sums are reported as lower bounds and NOT graded.
    osc_subth's schematic carries an ideal ~1 uA bias divider that is not gated by `en`: it is included.
  * Spec row 7: active target < 100 uW, fallback < 500 uW, stretch < 20 uW; idle < 1 uW, < 10 uW, < 100 nW.
    Cells not gradable make the row INCOMPLETE; the row is never reported PASS with ungraded cells.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

# Report loading and the oscillator list are defined once, in sensitivity/analyze.py. `python3 -I` drops
# the script directory from sys.path, so the module is loaded by path via the shared sim/ helper.
sys.path.insert(0, os.path.join(HERE, ".."))
import _siblings  # noqa: E402

_SENS = _siblings.load("sensitivity", "analyze")
OSCS, _load, _remote = _SENS.OSCS, _SENS._load, _SENS._remote
BOUNDS_UW = {"active": (100.0, 500.0, 20.0), "idle": (1.0, 10.0, 0.1)}
# Gradability is the #8 rule, not a power-side threshold: freq_from_crossings drops SKIP_EDGES start-up
# edges and then needs MIN_CYCLES full cycles, i.e. MIN_CYCLES + 1 further crossings. A cell the #8 surface
# records as MISSING must not be graded for power here, so the count comes from _SENS, never a literal.
MIN_EDGES = _SENS.SKIP_EDGES + _SENS.MIN_CYCLES + 1


def active_current(corner):
    """Mean supply current |i_avg| (A) for a gradable active corner, else None.

    A corner is gradable iff the unit passed, t_rise has at least MIN_EDGES rising
    crossings (the #8 oscillation rule), and i_avg is present.
    """
    if corner["status"] != "pass":
        return None
    m = {x["name"]: x for x in corner["measurements"]}
    cr = ((m.get("t_rise") or {}).get("crossings") or {}).get("times") or []
    v_i = (m.get("i_avg") or {}).get("value")
    if len(cr) >= MIN_EDGES and v_i is not None:
        return abs(v_i)
    return None


def active_gradable(corner):
    """Whether an active-power corner meets the row-7 gradability rule."""
    return active_current(corner) is not None


def extract(paths):
    rows, envs = [], []
    for p in paths:
        rep = _load(p)
        path = rep["netlist"]["path"]
        kind = "idle" if "idle_" in path else "active"
        osc = next(o for o in OSCS if o in path)
        rem, runner_pdk = _remote(rep)
        envs.append({"report": p, "kind": kind, "oscillator": osc, "job_id": rem.get("job_id"),
                     "job_ids": rem.get("job_ids"), "runner_pdk": runner_pdk})
        for c in rep["corners"]:
            v = c["supply_v"]["vdd"]
            if kind == "active":
                cur = active_current(c)
            elif c["status"] == "pass":
                m = {x["name"]: x for x in c["measurements"]}
                v_i = (m.get("i_vdd") or {}).get("value")
                cur = abs(v_i) if v_i is not None else None
            else:
                cur = None
            rows.append({"kind": kind, "osc": osc, "process": c["process"], "vdd": round(v, 2), "temp_c": c["temperature_c"],
                         "i_a": cur, "unit_status": c["status"]})
    return {"kind": "SIMULATED", "rows": rows, "environment": envs}


def grade(tab):
    out = {"scope": "oscillator bank only; counter power NOT covered", "kind": "SIMULATED"}
    cells = {(p, v, t) for r in tab["rows"] for p, v, t in [(r["process"], r["vdd"], r["temp_c"])]}
    get = {(r["kind"], r["osc"], r["process"], r["vdd"], r["temp_c"]): r["i_a"] for r in tab["rows"]}
    act, idle = {}, {}
    for (p, v, t) in sorted(cells):
        for o in OSCS:
            i = get.get(("active", o, p, v, t))
            if i is not None:
                act["%s|%s|%.2f|%d" % (o, p, v, t)] = v * i * 1e6
        parts = [get.get(("idle", o, p, v, t)) for o in OSCS]
        s = sum(x for x in parts if x is not None) * v * 1e6
        idle["%s|%.2f|%d" % (p, v, t)] = {"uW": s, "oscillators_present": sum(x is not None for x in parts),
                                         "complete": all(x is not None for x in parts)}
    a_exp, i_exp = 5 * 45, 45
    out["active"] = {"cells_graded": len(act), "cells_expected": a_exp, "uW": act}
    out["idle"] = {"cells_graded": sum(c["complete"] for c in idle.values()), "cells_expected": i_exp, "cells": idle}
    for k, d in (("active", act), ("idle", {a: c["uW"] for a, c in idle.items() if c["complete"]})):
        if d:
            b = max(d, key=d.get)
            out[k]["binding_cell"], out[k]["worst_uW"] = b, d[b]
            t_, f_, s_ = BOUNDS_UW[k]
            full = out[k]["cells_graded"] == out[k]["cells_expected"]
            def v(bound):
                if not full:
                    return "FAIL (worst graded cell exceeds)" if d[b] >= bound else "INCOMPLETE (ungraded cells remain)"
                return "PASS" if d[b] < bound else "FAIL"
            out[k]["target"], out[k]["fallback"], out[k]["stretch"] = v(t_), v(f_), v(s_)
        else:
            out[k]["target"] = out[k]["fallback"] = out[k]["stretch"] = "NOT GRADED"
    return out


def main(a):
    if len(a) >= 3 and a[1] == "extract" and "-o" in a:
        i = a.index("-o")
        json.dump(extract(a[2:i]), open(a[i + 1], "w"), indent=1, sort_keys=True)
        return 0
    if len(a) >= 3 and a[1] == "grade":
        r = grade(json.load(open(a[2])))
        if "--json" in a:
            json.dump(r, open(a[a.index("--json") + 1], "w"), indent=1, sort_keys=True)
        for k in ("active", "idle"):
            d = r[k]
            print(k, "cells %d/%d" % (d["cells_graded"], d["cells_expected"]), "worst uW", d.get("worst_uW"), "at", d.get("binding_cell"),
                  "| target", d["target"], "| fallback", d["fallback"], "| stretch", d["stretch"])
        return 0
    sys.exit(__doc__)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
