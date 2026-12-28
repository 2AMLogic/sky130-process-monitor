#!/usr/bin/env python3
"""Post-process the osc_subth cold-corner iteration reports (issue #278) into the
comparison tables of `sim/sensitivity/records/2026-11-21-osc-subth-cold-iteration.md`.

    python3 -I sim/subthreshold/variants/compare.py            # print every table
    python3 -I sim/subthreshold/variants/compare.py --selftest # synthetic-data checks

The tables use committed klt reports and four baseline frequencies quoted from PR #297.
The shared sensitivity analyzer estimates frequency from at least five VDD/2 rising-edge
intervals after discarding three start-up edges. One eleven-stage fill uses only its
final five periods because the earlier crossings contain chatter. Row sensitivities and
counter-valid margins use the same analyzer for the baseline and all variants.

SIMULATED figures only, schematic-level; nothing measured. Counts are expected counts,
f_Hz * 2^k / 10 MHz (spec section 5 gate convention); no estimate accuracy is quoted.
"""
import gzip
import json
import math
import os
import sys
from statistics import median, stdev
from tempfile import TemporaryDirectory
from unittest import TestCase

HERE = os.path.dirname(os.path.abspath(__file__))
SENS = os.path.join(HERE, "..", "..", "sensitivity")
sys.path.insert(0, SENS)
import analyze  # noqa: E402  (sim/sensitivity/analyze.py, stdlib only)

REPORTS = os.path.join(HERE, "reports")
# The committed bank tables, in the load-bearing order of
# records/2026-11-14-osc-subth-gate-sizing.md section 1 (osc_subth rows are replaced by
# the variant's; probe_wire_sf_relaxed keeps osc_wire sf/1.98 V/-40 C resolvable).
BANK = [
    "grid_osc_hd_5p.json.gz", "grid_osc_hd.json.gz", "grid_osc_nmos.json.gz",
    "grid_osc_pmos.json.gz", "grid_osc_wire.json.gz", "grid_osc_wire_sf_cold.json.gz",
    "probe_wire_sf_relaxed.json.gz",
]
BANK_MC = ["mc_osc_hd.json.gz", "mc_osc_nmos.json.gz", "mc_osc_pmos.json.gz",
           "mc_osc_wire.json.gz"]
BASELINE_SUBTH = ["grid_osc_subth.json.gz", "grid_osc_subth_sf_cold.json.gz"]
# Each dated grid is followed by exactly the cold fills that override it.
FREQUENCY_REPORTS = {
    "vbp_2_3": {
        "grid_osc_subth_vbp_2_3": "klt-sim-eb406f5eddf5",
    },
    "vbp_1_2": {
        "grid_osc_subth_vbp_1_2": "klt-sim-cca54364a447",
    },
    "hw3": {
        "grid_osc_subth_hw3": "klt-sim-d52979abfb9c",
        "cold_osc_subth_hw3_ss_1.62V_-40C": "klt-sim-8da0122164e6",
        "cold_osc_subth_hw3_ss_1.8V_-40C": "klt-sim-811e674ca893",
        "cold_osc_subth_hw3_sf_1.62V_-40C": "klt-sim-744e3ca506e7",
        "cold_osc_subth_hw3_sf_1.8V_-40C": "klt-sim-1e4044733a0b",
        "cold_osc_subth_hw3_sf_1.98V_-40C": "klt-sim-8e10f0ba9b0a",
    },
    "hl35": {
        "grid_osc_subth_hl35": "klt-sim-d8fdb1c61004",
    },
    "st11": {
        "grid_osc_subth_st11": "klt-sim-be45f6c447a9",
        "cold_osc_subth_st11_ss_1.62V_-40C": "klt-sim-baa7becb956f",
        "cold_osc_subth_st11_ss_1.8V_-40C": "klt-sim-155a79877575",
        "cold_osc_subth_st11_sf_1.62V_-40C": "klt-sim-d3aaae864648",
        "cold_osc_subth_st11_sf_1.8V_-40C": "klt-sim-68fa709fd02a",
        "cold_osc_subth_st11_sf_1.98V_-40C": "klt-sim-ec3e8785efdc",
    },
}
MC_JOBS = {
    "vbp_2_3": "klt-sim-4d8ec8943d3d",
    "vbp_1_2": "klt-sim-13b89fdbdefb",
    "hw3": "klt-sim-7b3a20cc30c4",
    "hl35": "klt-sim-1adddabf4b9c",
    "st11": "klt-sim-07eec9241b4c",
}
# Traces whose post-start-up crossings include chatter pairs: (report, final complete
# intervals to use). The shared skip-3 rule counts each pair as a cycle and reads high.
SETTLED_TAIL = {"cold_osc_subth_st11_sf_1.62V_-40C.json.gz": 5}
# The five cold cells of the issue (osc_subth at -40 C: ss 1.62/1.80 V, sf 1.62/1.80/1.98 V).
COLD = [("ss", 1.62), ("ss", 1.80), ("sf", 1.62), ("sf", 1.80), ("sf", 1.98)]
# Baseline frequencies at those cells from the committed reports (grid + the 10 ms
# sf/1.98 V fill) and -- the four cells main cannot resolve -- from the #277 single-cell
# fleet reports quoted in its record (PR #297, branch feature/issue-277; not on main), as
# of commit 71950612d64a (sim/solve/records/2026-11-21-rows1-4-fulltable.md there).
# sf/1.62 V discards a start-up burst by taking crossings from 2 ms.
BASELINE_COLD_QUOTED = {("ss", 1.62): 1251.87, ("ss", 1.80): 3043.81,
                        ("sf", 1.62): 404.46, ("sf", 1.80): 586.21,
                        ("sf", 1.98): 1057.37}
REF_HZ = 1e7
K_DEFAULT, K_LONG = 10, 14


def _p(*a):
    print(*a)


def _load(path):
    op = gzip.open if path.endswith(".gz") else open
    with op(path, "rt") as f:
        return json.load(f)


def _report_path(name):
    return os.path.join(SENS, "records", "reports", name)


def _read_reports(paths):
    """[(path, decoded report)] for reports that carry no testbench or fleet-job check."""
    return [(path, _load(path)) for path in paths]


def _checked_report(name, bench, job, directory):
    """(path, decoded report). Callers use this decode, never a second read of the path, so the
    data they print is the data that passed the check."""
    path = os.path.join(directory, name + ".json.gz")
    rep = _load(path)
    if rep["netlist"]["path"] != "sim/subthreshold/variants/" + bench + ".spice":
        raise ValueError(f"{name}: unexpected testbench {rep['netlist']['path']}")
    if rep["environment"]["remote"]["job_id"] != job:
        raise ValueError(f"{name}: expected fleet job {job}")
    return path, rep


def _var_reports(stem, directory=REPORTS):
    bench = "tb_osc_subth_" + stem
    return [_checked_report(name, bench, job, directory)
            for name, job in FREQUENCY_REPORTS[stem].items()]


def counts(f_hz, k):
    return None if f_hz is None else f_hz * (2 ** k) / REF_HZ


def settled_frequency(times, intervals):
    """Use the last complete intervals, still excluding the start-up crossings."""
    skip = max(analyze.SKIP_EDGES, len(times) - intervals - 1)
    return analyze.freq_from_crossings(times, skip=skip, min_cycles=intervals)


def frequency_rows(reports):
    """Rows of the decoded (path, report) pairs, in the declared last-fill-wins ordering. A
    list, so one extraction can serve every table that reads the same reports."""
    out = []
    for path, rep in reports:
        rows = analyze.report_rows(rep)
        tail = SETTLED_TAIL.get(os.path.basename(path))
        if tail:
            row, = rows
            corner, = rep["corners"]
            times = corner["measurements"][0]["crossings"]["times"]
            row["f_hz"] = settled_frequency(times, tail)
        out.extend(rows)
    return out


def spacing_screen(times):
    """(short, long, total, median Hz) of the post-start-up intervals outside 0.5-1.5x median."""
    t = times[analyze.SKIP_EDGES:]
    d = [b - a for a, b in zip(t, t[1:])]
    if not d:
        return None
    med = median(d)
    return (sum(x < 0.5 * med for x in d), sum(x > 1.5 * med for x in d), len(d), 1.0 / med)


def cold_spacing(reports):
    """spacing_screen per cold cell, last report wins (as for the frequencies)."""
    out = {}
    for _path, rep in reports:
        for c in rep["corners"]:
            cell = (c["process"], round(c["supply_v"]["vdd"], 2))
            if c["temperature_c"] == -40 and cell in COLD:
                times = (c["measurements"][0].get("crossings") or {}).get("times") or []
                out[cell] = spacing_screen(times)
    return out


def below_one_count(tab):
    """(V, T) cells where any corner of any oscillator reads under one count at k = 10. The
    +-0.5-count quantization model behind analyze.margin does not hold there."""
    return {(v, t) for (_o, _p, v, t), f in tab.items()
            if f is not None and counts(f, K_DEFAULT) < 1}


def freq_rows(rows):
    """{(process, V, T): (f_hz, n_edges)} of the osc_subth rows, last fill wins."""
    return {(r["process"], round(r["vdd"], 2), r["temp_c"]): (r["f_hz"], r["n_edges"])
            for r in rows if r["osc"] == "osc_subth"}


def nominal_draws(mc):
    """Return usable nominal frequencies keyed by mismatch seed, independent of report order."""
    key = "osc_subth|tt|1.80|27"
    seeds = mc["mismatch_seeds"][key]
    values = mc["samples"][key]
    if len(values) != len(seeds) or None in seeds or len(set(seeds)) != len(seeds):
        raise ValueError("missing or duplicate nominal mismatch seed")
    return {seed: value for seed, value in zip(seeds, values) if value is not None}


def matched_sigma(draws, seeds):
    if not seeds <= draws.keys():
        raise ValueError("missing a matched nominal mismatch draw")
    return stdev(math.log(draws[seed]) for seed in sorted(seeds))


def margins(tab, sigma, invalid):
    """(absolute, ratio-only) minima with the supplied per-oscillator noise terms."""
    out = {}
    for iv, v in enumerate(analyze.VDD):
        for it, t in enumerate(analyze.TEMP):
            if (v, t) in invalid:
                out[v, t] = (None, None, None, None)
                continue
            a, pa = analyze.margin(tab, iv, it, sigma, ratio=False)
            r, pr = analyze.margin(tab, iv, it, sigma, ratio=True)
            out[v, t] = (a, pa, r, pr)
    return out


def margin_text(value, invalid):
    if invalid:
        return "invalid (<1 count)"
    return "%.3f" % value if value is not None else "ungradable"


def sensitivity_rows(tab):
    out = {}
    for iv in range(len(analyze.VDD)):
        for it in range(len(analyze.TEMP)):
            out[(analyze.VDD[iv], analyze.TEMP[it])] = analyze.sensitivity_row(
                tab, "osc_subth", iv, it)
    return out


def cold_summary(label, cold_hz, sigma):
    """Summarize all five cells with the other four gates at the default k."""
    if any(cold_hz[cell] is None for cell in COLD):
        return f"| {label} | incomplete | — | — | — | — | {sigma:.5f} |"
    proc, v = min(COLD, key=cold_hz.__getitem__)
    f = cold_hz[proc, v]
    k = max(K_DEFAULT, math.ceil(math.log2(REF_HZ / f)))
    gate_us = (4 * 2**K_DEFAULT + 2**k) / REF_HZ * 1e6
    return (f"| {label} | {proc} / {v:.2f} | {counts(f, K_DEFAULT):,.3f} | "
            f"{counts(f, K_LONG):,.3f} | {k} | {gate_us:,.1f} | {sigma:.5f} |")


def probe_table():
    """Header DC probe (reports/probe_hdr.json.gz): Id of the baseline/variant header
    devices at the |Vgs| drives the levers actually reach, per corner. The probe is the
    gen_probe.py convention: Vdd fixed 1.8 V, |Vds| = 0.90 V -- a device characterization,
    not the ring's operating point."""
    _path, rep = _checked_report("probe_hdr", "probe_hdr_tb", "klt-sim-e4146e972028", REPORTS)
    data = {}
    for c in rep["corners"]:
        corner = (c["process"], c["temperature_c"])
        vals = {}
        for m in c["measurements"]:
            if m["status"] == "pass" and m["value"] is not None:
                vals[m["name"]] = abs(m["value"])
        data[corner] = vals
    devs = {"baseline/st11": "l050_w042", "hw3": "l050_w126", "hl35": "l035_w042"}
    # |Vgs| the divider ratios reach at the three VDDs (vbp = Rb1/(Rb0+Rb1)):
    _p("### Header Id (A) from the DC probe: device x |Vgs| at the cold corners and the tt/27 control")
    _p("| device / lever | corner | Id @ 0.30 V | @ 0.54 | @ 0.60 | @ 0.66 | @ 0.81 | @ 0.90 | @ 0.99 |")
    _p("|---|---|---|---|---|---|---|---|---|")
    for label, dev in devs.items():
        for corner in [("ss", -40), ("sf", -40), ("tt", 27)]:
            vals = data.get(corner, {})
            cells = []
            for vg in (0.30, 0.54, 0.60, 0.66, 0.81, 0.90, 0.99):
                v = vals.get("i%03d_%s" % (round(vg * 100), dev))
                cells.append("%.3g" % v if v is not None else "-")
            _p("| %s | %s / %d C | %s |" % (label, corner[0], corner[1], " | ".join(cells)))
    _p()
    _p("Divider-ratio mapping (|Vgs| = (1 - Rb1/(Rb0+Rb1)) x VDD): baseline 0.8333 ratio "
       "-> 0.27/0.30/0.33 V at 1.62/1.80/1.98 V; vbp_2_3 -> 0.54/0.60/0.66 V; "
       "vbp_1_2 -> 0.81/0.90/0.99 V. The hw3/hl35 rows read the baseline drive "
       "(0.27/0.30/0.33 V) on their own device row; |Vds| = 0.90 V and Vdd = 1.8 V throughout.")
    _p()


def probe_endpoint_table():
    """Header currents from the single-unit DC probes at the two cold process corners."""
    _p("### Simulated header current at the baseline divider biases (local DC probes, −40 °C)")
    _p("| Process | Header | 0.27 V (1.62 V supply) | 0.30 V (1.80 V) | 0.33 V (1.98 V) |")
    _p("|---|---|---:|---:|---:|")
    for process in ("ss", "sf"):
        name = f"probe_hdr_{process}_-40C_local.json.gz"
        rep = _load(os.path.join(REPORTS, name))
        c, = rep["corners"]
        if (rep["netlist"]["path"] != "sim/subthreshold/variants/probe_hdr_tb.spice"
                or (c["process"], c["temperature_c"], c["supply_v"]["vdd"]) != (process, -40, 1.8)
                or rep["status"] != "pass" or c["status"] != "pass"):
            raise ValueError(f"{name}: unexpected bench, corner or simulation status")
        amps = {m["name"]: abs(m["value"]) for m in c["measurements"] if m["status"] == "pass"}
        for label, dev in (("baseline/st11", "l050_w042"), ("hw3", "l050_w126"), ("hl35", "l035_w042")):
            currents = [amps[f"i{v:03d}_{dev}"] for v in (27, 30, 33)]
            _p(f"| {process} | {label} | " + " | ".join(f"{a:.3g} A" for a in currents) + " |")
    _p()


def main():
    _p("## Control: the committed baseline reports reproduce the 1057.37 Hz cell")
    base_ext = frequency_rows(_read_reports([_report_path(n) for n in BASELINE_SUBTH]))
    base_rows = freq_rows(base_ext)
    ctrl = base_rows.get(("sf", 1.98, -40), (None, None))
    _p("sf / 1.98 V / -40 C: f = %s Hz (n_edges = %s) -- grid_osc_subth + grid_osc_subth_sf_cold"
       % (("%.2f" % ctrl[0]) if ctrl[0] else "MISSING", ctrl[1]))
    _p()

    _p("## Baseline bank margins (committed reports only, default gate 2^10 at 10 MHz)")
    bank_mc = analyze.extract_mc([_report_path(n) for n in BANK_MC])
    _, bank_sigma = analyze.mc_sigmas(bank_mc)
    base_mc = analyze.extract_mc([_report_path("mc_osc_subth.json.gz")])
    _, base_historical = analyze.mc_sigmas(base_mc)
    base_draws = nominal_draws(base_mc)
    seeds = set(base_draws)
    if len(seeds) != 20:
        raise ValueError("expected 20 usable nominal baseline draws")
    base_sigma = matched_sigma(base_draws, seeds)
    _p("Baseline osc_subth sigma(ln f): %.5f (five-corner pooled RMS, historical); "
       "%.5f (20 matched tt seeds, used in margins)." % (base_historical["osc_subth"], base_sigma))
    _p()
    bank_tab = analyze.table(frequency_rows(_read_reports([_report_path(n) for n in BANK])))
    base_tab = {**bank_tab, **analyze.table(base_ext)}
    base_cold = {cell: base_rows[(*cell, -40)][0] or BASELINE_COLD_QUOTED[cell] for cell in COLD}
    base_low = below_one_count(base_tab)
    base_low.update((v, -40) for (_, v), f in base_cold.items() if counts(f, K_DEFAULT) < 1)
    bm = margins(base_tab, dict(bank_sigma, osc_subth=base_sigma), base_low)
    base_sens = sensitivity_rows(base_tab)
    _p("| V | T | abs | pair | ratio | pair |")
    _p("|---|---|-----|------|-------|------|")
    for (v, t), (a, pa, r, pr) in sorted(bm.items()):
        _p("| %.2f | %d | %s | %s | %s | %s |" % (
            v, t, margin_text(a, (v, t) in base_low), pa or "-",
            margin_text(r, (v, t) in base_low), pr or "-"))
    _p()
    _p("Baseline osc_subth sensitivity rows (scaled dV/dT/dPn/dPp of ln f), where gradable:")
    _p("| V | T | dV | dT | dPn | dPp |")
    _p("|---|---|----|----|-----|-----|")
    for (v, t), row in sorted(base_sens.items()):
        if row:
            _p("| %.2f | %d | %.3f | %.3f | %.3f | %.3f |" % (v, t, *row))
    _p()

    summary = [cold_summary("baseline‡", base_cold, base_sigma)]
    var_rows = {}
    for stem in FREQUENCY_REPORTS:
        vreports = _var_reports(stem)
        vext = frequency_rows(vreports)
        rows = freq_rows(vext)
        var_rows[stem] = rows
        _p("## Variant %s" % stem)
        _p("Reports (order is load-bearing, last wins): %s"
           % [os.path.basename(p) for p, _rep in vreports])
        _p()
        _p("### The five cold cells (-40 C; SIMULATED, sensitivity bench, VDD/2 crossings)")
        _p("| cell | baseline f (Hz) | %s f (Hz) | edges | counts @ k=10 | counts @ k=14 |" % stem)
        _p("|------|-----------------|-----------|-------|--------------|--------------|")
        for p, v in COLD:
            f, e = rows.get((p, v, -40), (None, None))
            committed = base_rows.get((p, v, -40), (None, None))[0]
            b = committed or BASELINE_COLD_QUOTED[(p, v)]
            mark = "" if committed else " UNVERIFIED (quoted from PR #297, not committed)"
            c10, c14 = counts(f, K_DEFAULT), counts(f, K_LONG)
            _p("| %s / %.2f V | %.2f%s | %s | %s | %s | %s |" % (
                p, v, b, mark, ("%.2f" % f) if f else "MISSING", e,
                ("%.3f%s" % (c10, " **<1**" if c10 is not None and c10 < 1 else "")) if c10 else "-",
                ("%.3f%s" % (c14, " **<1**" if c14 is not None and c14 < 1 else "")) if c14 else "-"))
        _p()
        cov = sum(1 for k in rows if rows[k][0])
        fs = [(f, k) for k, (f, _e) in rows.items() if f]
        _p("### 45-cell coverage and reported extrema (fast-cell frequencies provisional)")
        _p("- resolved cells: %d / 45" % cov)
        if fs:
            _p("- min f = %.2f Hz at %s %.2f V %d C; max f = %.4g Hz at %s %.2f V %d C; ratio %.4g"
               % (min(fs)[0], min(fs)[1][0], min(fs)[1][1], min(fs)[1][2],
                  max(fs)[0], max(fs)[1][0], max(fs)[1][1], max(fs)[1][2],
                  max(fs)[0] / min(fs)[0]))
        _p()
        mc_path, _rep = _checked_report("mc_osc_subth_" + stem, "tb_osc_subth_" + stem,
                                        MC_JOBS[stem], REPORTS)
        mc = analyze.extract_mc([mc_path])
        per, _ = analyze.mc_sigmas(mc)
        cell = per["osc_subth"][("tt", 1.8, 27)]
        sigma = matched_sigma(nominal_draws(mc), seeds)
        _p("### Nominal mismatch MC (tt / 1.80 V / 27 C, seed 20261105, scale 1)")
        _p("- usable draws %d / %d, sigma(ln f) = %.5f" % (cell[1], cell[2], cell[0]))
        _p("- same 20 seeds as baseline, sigma(ln f) = %.5f (used in margins)" % sigma)
        _p()
        cold = {cell: rows.get((*cell, -40), (None, None))[0] for cell in COLD}
        summary.append(cold_summary(stem, cold, sigma))
        tab = {**bank_tab, **analyze.table(vext)}
        low = below_one_count(tab)
        mm = margins(tab, dict(bank_sigma, osc_subth=sigma), low)
        screen = cold_spacing(vreports)
        _p("### Crossing-spacing screen at the five cold cells (after the 3 start-up edges)")
        _p("| cell | intervals < 0.5x median | > 1.5x median | total | 1 / median (Hz) |")
        _p("|---|---:|---:|---:|---:|")
        for p, v in COLD:
            if screen.get((p, v)):
                _p("| %s / %.2f V | %d | %d | %d | %.2f |" % (p, v, *screen[(p, v)]))
        _p()
        _p("### Row-2 margins with %s (default gate, matched osc_subth draws; other four fixed)" % stem)
        shared = []
        _p("| V | T | abs | pair | ratio | pair | vs baseline abs | vs baseline ratio |")
        _p("|---|---|-----|------|-------|------|-----------------|-------------------|")
        for (v, t), (a, pa, r, pr) in sorted(mm.items()):
            ba, _bpa, br, _bpr = bm[(v, t)]
            bad = (v, t) in low
            ok = None not in (a, r, ba, br)
            if ok:
                shared.append((a - ba, r - br))
            _p("| %.2f | %d | %s | %s | %s | %s | %s | %s |" % (
                v, t, margin_text(a, bad), pa or "-", margin_text(r, bad), pr or "-",
                "%.3f" % (a / ba) if ok and ba else "-", "%.3f" % (r / br) if ok and br else "-"))
        _p()
        _p("Totals over the %d cells valid and gradable for both: ratio margin higher in %d, "
           "lower in %d; absolute higher in %d, lower in %d."
           % (len(shared), sum(r > 0 for _a, r in shared), sum(r < 0 for _a, r in shared),
              sum(a > 0 for a, _r in shared), sum(a < 0 for a, _r in shared)))
        _p()
        srows = sensitivity_rows(tab)
        _p("### %s sensitivity rows (scaled), where gradable" % stem)
        _p("| V | T | dV | dT | dPn | dPp | baseline dT |")
        _p("|---|---|----|----|-----|-----|-------------|")
        for (v, t), row in sorted(srows.items()):
            if row:
                brow = base_sens[(v, t)]
                _p("| %.2f | %d | %.3f | %.3f | %.3f | %.3f | %s |" % (
                    v, t, row[0], row[1], row[2], row[3],
                    ("%.3f" % brow[1]) if brow else "-"))
        _p()
    _p("## Divider idle current (derived from the netlist resistors, not simulated)")
    _p("Every variant keeps Rb0+Rb1 = 1.8 M exactly, so the divider draws "
       "V/1.8 M: %.2f / %.2f / %.2f uA at 1.62 / 1.80 / 1.98 V."
       % (1.62 / 1.8, 1.8 / 1.8, 1.98 / 1.8))
    _p()
    probe_table()
    probe_endpoint_table()
    _p("### Stage count: st11 / baseline frequency at the five cold cells (15/11 = 1.364)")
    st11 = var_rows["st11"]
    _p("| cell | baseline f (Hz) | st11 f (Hz) | ratio |")
    _p("|---|---:|---:|---:|")
    for p, v in COLD:
        f = st11[(p, v, -40)][0]
        _p("| %s / %.2f V | %.2f | %.2f | %.3f |" % (p, v, base_cold[(p, v)], f, f / base_cold[(p, v)]))
    _p()
    _p("### Minimum expected counts over the five cold cells")
    _p("| Variant | Limiting cell (process / V) | Min @ k=10 | Min @ k=14 | "
       "First k ≥ 10 with ≥1 count | Five gate windows (µs) | σ(ln f), 20 matched tt seeds |")
    _p("|---|---|---:|---:|---:|---:|---:|")
    for summary_row in summary:
        _p(summary_row)


def selftest():
    # counts math, extraction rule reuse, and margin smoke on synthetic tables.
    assert abs(counts(9765.625, 10) - 1.0) < 1e-9
    assert abs(counts(1057.366320595822, 14) - 1.73239) < 1e-4
    # A chatter pair inflates the edge count but not the settled-tail frequency.
    times = [0., 1., 2., 3., 3.001, 4., 5., 6., 7., 8., 9.]
    assert abs(settled_frequency(times, 5) - 1.0) < 1e-9
    assert settled_frequency(times[:8], 5) is None  # fewer than five post-startup periods
    assert spacing_screen(times)[:3] == (1, 0, 7)
    low_tab = {("osc_subth", "ss", 1.98, -40): 9000., ("osc_subth", "tt", 1.8, 27): 1e6}
    assert below_one_count(low_tab) == {(1.98, -40)}
    assert margin_text(0.8, True) == "invalid (<1 count)"
    assert margin_text(0.0, False) == "0.000"
    cold = dict.fromkeys(COLD, 1e5)
    cold[("ss", 1.62)] = REF_HZ / 2**14
    assert "| ss / 1.62 | 0.062 | 1.000 | 14 | 2,048.0 |" in cold_summary("test", cold, 0.2)
    # A different order and a non-matching outlier cannot change a paired comparison.
    seeds = {3, 7, 11}
    key = "osc_subth|tt|1.80|27"
    mc = {"samples": {key: [1e9, 3., 9., 1.]}, "mismatch_seeds": {key: [99, 7, 11, 3]}}
    check = TestCase()
    check.assertAlmostEqual(matched_sigma(nominal_draws(mc), seeds), math.log(3))
    with check.assertRaisesRegex(ValueError, "missing a matched"):
        matched_sigma({3: 1., 7: 3.}, seeds)

    with TemporaryDirectory() as directory:
        # A settled-window override belongs to its source trace, even when another
        # report supplies the same oscillator and corner later in the input list.
        paths = []
        for name, crossing_times in [(next(iter(SETTLED_TAIL)), times),
                                     ("later.json.gz", [2 * i for i in range(10)])]:
            corner = {"process": "sf", "supply_v": {"vdd": 1.62}, "temperature_c": -40,
                      "measurements": [{"crossings": {"times": crossing_times}}], "status": "pass"}
            path = os.path.join(directory, name)
            with gzip.open(path, "wt") as f:
                json.dump({"netlist": {"path": "tb_osc_subth_st11.spice"}, "corners": [corner]}, f)
            paths.append(path)
        reports = _read_reports(paths)
        assert freq_rows(frequency_rows(reports))["sf", 1.62, -40][0] == 0.5
        assert freq_rows(frequency_rows(reports[::-1]))["sf", 1.62, -40][0] == 1.0
        # A table built once and overlaid with a separately indexed fill is the ordered
        # combined table, and the later fill wins the cell the two share.
        early, late = frequency_rows(reports[1:]), frequency_rows(reports[:1])
        overlaid = {**analyze.table(early), **analyze.table(late)}
        assert overlaid == analyze.table(early + late)
        assert overlaid["osc_subth", "sf", 1.62, -40] == 1.0

        def fixture(name, stem, job, corners=()):
            path = os.path.join(directory, name + ".json.gz")
            rep = {"netlist": {"path": f"sim/subthreshold/variants/tb_osc_subth_{stem}.spice"},
                   "environment": {"remote": {"job_id": job}}, "corners": list(corners)}
            with gzip.open(path, "wt") as f:
                json.dump(rep, f)
            return path

        grid = "grid_osc_subth_hl35"
        fixture("fast_osc_subth_hl35_unlisted", "hw3", "extra")
        job_id = FREQUENCY_REPORTS["hl35"][grid]
        path = fixture(grid, "hl35", job_id)
        assert [p for p, _rep in _var_reports("hl35", directory)] == [path]
        for stem, job in [("hw3", job_id), ("hl35", "later-run")]:
            fixture(grid, stem, job)
            with check.assertRaises(ValueError):
                _var_reports("hl35", directory)

        # A report replaced after its check cannot reach the frequencies (settled-tail
        # crossings included) or the spacing screen; the next read rejects it.
        def st11_fixtures(job_suffix, scale):
            for name, job in FREQUENCY_REPORTS["st11"].items():
                supply = 1.62 if "1.62V" in name else 1.8
                process = "sf" if "_sf_" in name else "ss"
                cell = {"process": process, "supply_v": {"vdd": supply}, "temperature_c": -40,
                        "measurements": [{"crossings": {"times": [scale * x for x in times]}}],
                        "status": "pass"}
                fixture(name, "st11", job + job_suffix, [cell])

        st11_fixtures("", 1)
        checked = _var_reports("st11", directory)
        before = frequency_rows(checked), cold_spacing(checked)
        st11_fixtures("-replaced", 2)
        assert (frequency_rows(checked), cold_spacing(checked)) == before
        with check.assertRaisesRegex(ValueError, "expected fleet job"):
            _var_reports("st11", directory)

        grid = "grid_osc_subth_hw3"
        fixture(grid, "hw3", FREQUENCY_REPORTS["hw3"][grid])
        with check.assertRaises(FileNotFoundError):
            _var_reports("hw3", directory)
    tab = {}
    for oi, o in enumerate(analyze.OSCS):
        for p in analyze.PROCESS:
            for v in analyze.VDD:
                for t in analyze.TEMP:
                    tab[(o, p, v, t)] = 1e6 * (1 + (0.1 + 0.05 * oi) * analyze.PROCESS.index(p)
                                               + (0.2 + 0.03 * oi) * analyze.VDD.index(v)
                                               + (0.05 + 0.01 * oi) * analyze.TEMP.index(t))
    sigma = {o: 0.01 for o in analyze.OSCS}
    tab["osc_subth", "ss", 1.98, -40] = 9000.
    invalid = below_one_count(tab)
    assert margins(tab, sigma, invalid)[1.98, -40] == (None, None, None, None)
    tab["osc_subth", "ss", 1.98, -40] = REF_HZ / 2**K_DEFAULT
    assert (1.98, -40) not in below_one_count(tab)
    a, pa = analyze.margin(tab, 1, 1, sigma, ratio=False)
    r, pr = analyze.margin(tab, 1, 1, sigma, ratio=True)
    assert a and a > 0 and r and r > 0 and pa and pr
    row = analyze.sensitivity_row(tab, "osc_subth", 1, 1)
    assert row and all(x is not None for x in row)
    _p("selftest OK")


if __name__ == "__main__":
    if "--selftest" in sys.argv[1:]:
        selftest()
    else:
        main()
