#!/usr/bin/env python3
"""Reduce the issue-#460 Monte Carlo reports under runs/ into the tables of the record
`sim/subthreshold/records/2026-12-26-mismatch-model-check.md` (SIMULATED; nothing measured).

    python3 -I sim/subthreshold/mismatch/analyze_mismatch.py             # tables to stdout
    python3 -I sim/subthreshold/mismatch/analyze_mismatch.py --append    # also append summary records
    python3 -I sim/subthreshold/mismatch/analyze_mismatch.py --selftest  # the statistics on synthetic data

Pure post-processing: runs no simulation. The reports are the `klt sim` reports of the
requests `gen_mismatch.py` writes (fleet job ids in each report's `environment.remote`). A
missing report prints as missing and nothing else is invented for it.

Statistics. Every spread is a sample standard deviation over the samples that produced a
value; its 95 % confidence interval is the exact chi-square interval for a normal sample,
sigma * sqrt((n-1) / chi2_{1-a/2}) .. sigma * sqrt((n-1) / chi2_{a/2}) with n-1 degrees of
freedom. A ratio of two spreads uses a normal approximation for the log standard deviation
ratio, treating the samples as independent. Each log standard deviation contributes variance
1/(2(n-1)), one quarter of the log-variance approximation.

PDK parameters. For each probed geometry the script reads, from the installed sky130A (the
root `sim/pdk.json` declares), the model bin the geometry falls in and the mismatch slopes that
bin's own expressions name -- the `slope/sqrt(l*w*mult)` terms of `vth0`, `toxe`, `voff` and
`nfactor`. An edge geometry (L or W equal to a bin boundary) takes the bin for which that value
is the upper bound: the bin ngspice-47 selects, as `showmod` showed on this host for the
oscillator's four geometries.
"""
import datetime
import glob
import gzip
import json
import math
import os
import random
import re
import statistics as st
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
RUNS = os.path.join(HERE, "runs")
RECORDS = os.path.join(REPO, "measurements", "subthreshold_records.jsonl")
OLD_RUNS = os.path.join(REPO, "sim", "subthreshold", "runs")
OLD_SENS = os.path.join(REPO, "sim", "sensitivity", "records", "reports")

# the temperatures come from sim/corner_box.json, the single source (issue #191); they are the bench's three points
TEMPS = json.load(open(os.path.join(REPO, "sim", "corner_box.json")))["temp_c"]
GROUPS = ("full", "header", "pfet", "nfet")
DEVS = ["h042", "h042x2", "h084", "h042b09", "h042b13", "p084", "p084x2", "p168", "n042", "n042x2", "n084"]
AREA_PAIRS = [("h042", "h042x2"), ("p084", "p084x2"), ("n042", "n042x2"),      # two in parallel: the same bin
              ("h042", "h084"), ("p084", "p168"), ("n042", "n084")]            # W doubled: the next bin up
CURRENT_FLOOR = 1.1e-14         # A: the flat off-state floor of sim/subthreshold/README.md at gmin 1e-15
N_STAGES = 14                   # starved stages of osc_subth; the enable NAND stage is not starved
NAN3 = (float("nan"),) * 3


def ttag(temp):
    return "t%d" % temp if temp >= 0 else "tm%d" % -temp

WHO = {"full": "all 46 MOSFETs", "header": "14 pfet_01v8_lvt headers", "pfet": "16 pfet_01v8", "nfet": "16 nfet_01v8"}


# --- statistics ---------------------------------------------------------------------
def _gser(a, x):
    ap, s = a, 1.0 / a
    d = s
    for _ in range(100000):
        ap += 1.0
        d *= x / ap
        s += d
        if abs(d) < abs(s) * 1e-16:
            break
    return s * math.exp(-x + a * math.log(x) - math.lgamma(a))


def _gcf(a, x):
    tiny = 1e-300
    b = x + 1.0 - a
    c = 1.0 / tiny
    d = 1.0 / b
    h = d
    for i in range(1, 100000):
        an = -i * (i - a)
        b += 2.0
        d = an * d + b
        if abs(d) < tiny:
            d = tiny
        c = b + an / c
        if abs(c) < tiny:
            c = tiny
        d = 1.0 / d
        de = d * c
        h *= de
        if abs(de - 1.0) < 1e-16:
            break
    return math.exp(-x + a * math.log(x) - math.lgamma(a)) * h


def chi2_cdf(x, k):
    """Chi-square CDF with k degrees of freedom."""
    if x <= 0:
        return 0.0
    a = k / 2.0
    x *= 0.5
    return _gser(a, x) if x < a + 1.0 else 1.0 - _gcf(a, x)


def chi2_ppf(p, k):
    """Chi-square quantile with k degrees of freedom (bisection on the CDF)."""
    if not 0.0 < p < 1.0:
        raise ValueError("p must be inside (0, 1)")
    lo, hi = 0.0, 1.0
    while chi2_cdf(hi, k) < p:
        hi *= 2.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if chi2_cdf(mid, k) < p:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def sigma_ci(xs, alpha=0.05):
    """(sigma, lo, hi): sample standard deviation and its chi-square 1-alpha interval."""
    if len(xs) < 2:
        return NAN3
    s = st.stdev(xs)
    d = len(xs) - 1
    return s, s * math.sqrt(d / chi2_ppf(1 - alpha / 2, d)), s * math.sqrt(d / chi2_ppf(alpha / 2, d))


def ratio_ci(s1, n1, s2, n2, alpha=0.05):
    """(ratio, lo, hi) of two sample spreads s1/s2; normal approximation on the log scale."""
    if n1 < 2 or n2 < 2 or s2 == 0:
        return NAN3
    r = s1 / s2
    se = math.sqrt(0.5 / (n1 - 1) + 0.5 / (n2 - 1))
    z = st.NormalDist().inv_cdf(1 - alpha / 2) * se
    return r, r * math.exp(-z), r * math.exp(z)


def lognorm_sum_sigma(sigma_stage, n_stage=N_STAGES, draws=100000, seed=20261226):
    """sigma(ln f) of a ring whose n_stage starved delays are iid lognormal with sigma(ln t) = sigma_stage."""
    rng = random.Random(seed)
    lf = []
    for _ in range(draws):
        t = 0.0
        for _ in range(n_stage):
            t += math.exp(rng.gauss(0.0, sigma_stage))
        lf.append(-math.log(t))
    return st.stdev(lf)


# --- reports ------------------------------------------------------------------------
def load(path):
    opener = gzip.open if path.endswith(".gz") else open
    with opener(path, "rt") as fh:
        return json.load(fh)


def corner_temp(c):
    return int(c["corner_id"].split("/")[2][:-1])


def sample_index(c):
    return int(c["corner_id"].rsplit("mc", 1)[1])


def series(report, name, temp=None):
    """[(sample_index, value)] of one measurement over the samples that produced a value."""
    out = []
    for c in report["corners"]:
        if temp is not None and corner_temp(c) != temp:
            continue
        for m in c["measurements"]:
            if m["name"] == name and m.get("value") is not None:
                out.append((sample_index(c), m["value"]))
    return sorted(out)


def jobs_of(remote):
    """The fleet job ids of a report: one job, or every shard / fleet member of a sharded run."""
    ids = [remote.get("job_id")] if remote.get("job_id") else []
    for key in ("shards", "fleet"):
        for m in remote.get(key) or []:
            if isinstance(m, dict) and m.get("job_id"):
                ids.append(m["job_id"])
    return ",".join(sorted(set(ids)))


def report_env(report):
    """What a report says about where it ran: one job, or every fleet member of a sharded run."""
    env = report["environment"]
    remote = env.get("remote") or {}
    members = ([remote] if remote.get("job_id") else []) + [m for m in (remote.get("fleet") or []) + (remote.get("shards") or [])
                                                           if isinstance(m, dict)]

    def vals(get):
        return ",".join(sorted({v for m in members for v in (get(m),) if v})) or None
    return {"ngspice": env.get("engine_version"), "job": jobs_of(remote),
            "runner_klt": vals(lambda m: m.get("runner_klt_version")),
            "client_klt": (report.get("provenance") or {}).get("klt_version"),
            "instance_type": vals(lambda m: m.get("instance_type")),
            "models_lib_sha256": env.get("models_lib_sha256"),
            "open_pdks": vals(lambda m: ((m.get("worker_environment") or {}).get("pdk") or {}).get("stamp_text"))}


def stem_report(stem):
    for suf in (".report.json.gz", ".report.json"):
        p = os.path.join(RUNS, stem + suf)
        if os.path.exists(p):
            return p
    return None


def get_report(stem):
    p = stem_report(stem)
    return (p, load(p)) if p else (None, None)


def fmt(ci, f="%.4f"):
    return (f + " [" + f + ", " + f + "]") % ci if ci and ci[0] == ci[0] else "n/a"


# --- the PDK's own mismatch parameters ---------------------------------------------
def _models(path):
    """({model name: {param: text}}, model order) of one sky130 model file."""
    out, order, cur = {}, [], None
    with open(path, errors="replace") as fh:
        for raw in fh:
            line = raw.rstrip("\n")
            if line.startswith(".model"):
                cur = line.split()[1]
                out[cur] = {}
                order.append(cur)
            elif cur and line.startswith("+"):
                for k, v in re.findall(r"(\w+)\s*=\s*(\{.*\}|\S+)", line):
                    out[cur][k] = v.strip()
    return out, order


def _params(path):
    with open(path, errors="replace") as fh:
        return {m.group(1).lower(): float(m.group(2)) for m in
                re.finditer(r"(?im)^\.param\s+(\S+)\s*=\s*([-+0-9.eE]+)\s*$", fh.read())}


PDK_FILES = {  # model key: (model file, mismatch file), relative to libs.ref/sky130_fd_pr/spice; what `tt` includes
    "sky130_fd_pr__nfet_01v8": ("sky130_fd_pr__nfet_01v8__tt.pm3.spice", "sky130_fd_pr__nfet_01v8__mismatch.corner.spice"),
    "sky130_fd_pr__pfet_01v8": ("sky130_fd_pr__pfet_01v8__tt.pm3.spice", "sky130_fd_pr__pfet_01v8__mismatch.corner.spice"),
    "sky130_fd_pr__pfet_01v8_lvt": ("sky130_fd_pr__pfet_01v8_lvt__tt.pm3.spice", "sky130_fd_pr__pfet_01v8_lvt__mismatch.corner.spice"),
}
GEOM = {  # device name: (model key, L um, W um, mult)
    "h042": ("sky130_fd_pr__pfet_01v8_lvt", 0.5, 0.42, 1), "h042x2": ("sky130_fd_pr__pfet_01v8_lvt", 0.5, 0.42, 2),
    "h084": ("sky130_fd_pr__pfet_01v8_lvt", 0.5, 0.84, 1), "h042b09": ("sky130_fd_pr__pfet_01v8_lvt", 0.5, 0.42, 1),
    "h042b13": ("sky130_fd_pr__pfet_01v8_lvt", 0.5, 0.42, 1),
    "p084": ("sky130_fd_pr__pfet_01v8", 0.15, 0.84, 1), "p084x2": ("sky130_fd_pr__pfet_01v8", 0.15, 0.84, 2),
    "p168": ("sky130_fd_pr__pfet_01v8", 0.15, 1.68, 1),
    "n042": ("sky130_fd_pr__nfet_01v8", 0.15, 0.42, 1), "n042x2": ("sky130_fd_pr__nfet_01v8", 0.15, 0.42, 2),
    "n084": ("sky130_fd_pr__nfet_01v8", 0.15, 0.84, 1),
}


def pdk_root():
    pdk = json.load(open(os.path.join(REPO, "sim", "pdk.json")))
    return os.path.realpath(os.path.expanduser(os.environ.get(pdk["root_override_env"], pdk["default_root"])))


def bin_for(models, order, L, W):
    """The model bin of an (L, W) in micrometre: of the bins containing the point, the one with the
    smallest upper bounds, so an edge value takes the bin it is the upper bound of."""
    best = None
    for name in order:
        p = models[name]
        if "lmin" not in p:
            continue
        if float(p["lmin"]) * 1e6 <= L <= float(p["lmax"]) * 1e6 and float(p["wmin"]) * 1e6 <= W <= float(p["wmax"]) * 1e6:
            key = (float(p["lmax"]), float(p["wmax"]))
            if best is None or key < best[0]:
                best = (key, name)
    return None if best is None else best[1]


def pdk_sigmas(dev, root=None):
    """The model's own one-sigma terms for one probed device: {term: {"slope", "sigma"}} plus the bin."""
    key, L, W, mult = GEOM[dev]
    d = os.path.join(root or pdk_root(), "libs.ref", "sky130_fd_pr", "spice")
    models, order = _models(os.path.join(d, PDK_FILES[key][0]))
    params = _params(os.path.join(d, PDK_FILES[key][1]))
    name = bin_for(models, order, L, W)
    if name is None:
        raise ValueError("no model bin for %s (L %g, W %g)" % (dev, L, W))
    p = models[name]
    scale = math.sqrt(L * W * mult)
    out = {"bin": name.split("__")[-1], "lmin_um": float(p["lmin"]) * 1e6, "lmax_um": float(p["lmax"]) * 1e6,
           "wmin_um": float(p["wmin"]) * 1e6, "wmax_um": float(p["wmax"]) * 1e6, "terms": {}}
    for prm in ("vth0", "toxe", "voff", "nfactor"):
        m = re.search(r"sky130_fd_pr__\w+?__%s_slope\d*" % prm, p[prm])
        if m:
            out["terms"][prm] = {"slope": params[m.group(0).lower()], "sigma": params[m.group(0).lower()] / scale}
    return out


# --- the runs, reduced to the record's tables (GitHub-flavoured markdown on stdout) ------------
WHAT = {  # device name: (what it is, geometry)
    "h042": ("header as wired: source at vdd (Vsb = 0)", "pfet_01v8_lvt W 0.42 L 0.5"),
    "h042x2": ("header, two in parallel", "pfet_01v8_lvt W 0.42 L 0.5, mult 2 m 2"),
    "h084": ("header, W doubled", "pfet_01v8_lvt W 0.84 L 0.5"),
    "h042b09": ("header, body-biased: Vsb 0.9 V, Vds 0.9 V", "pfet_01v8_lvt W 0.42 L 0.5"),
    "h042b13": ("header, body-biased: Vsb 1.35 V, Vds 0.45 V", "pfet_01v8_lvt W 0.42 L 0.5"),
    "p084": ("inverter and enable pfet", "pfet_01v8 W 0.84 L 0.15"),
    "p084x2": ("inverter pfet, two in parallel", "pfet_01v8 W 0.84 L 0.15, mult 2 m 2"),
    "p168": ("inverter pfet, W doubled", "pfet_01v8 W 1.68 L 0.15"),
    "n042": ("inverter nfet", "nfet_01v8 W 0.42 L 0.15"),
    "n042x2": ("inverter nfet, two in parallel", "nfet_01v8 W 0.42 L 0.15, mult 2 m 2"),
    "n084": ("enable nfet = inverter nfet with W doubled", "nfet_01v8 W 0.84 L 0.15"),
}


def device_rows(temp):
    path, rep = get_report("dev_mc_%s" % ttag(temp))
    if rep is None:
        return None
    rows = {}
    for dev in DEVS:
        mul = 2 if dev.endswith("x2") else 1
        v = [x for _, x in series(rep, "vth%dn_%s" % (round(1e-7 * mul * 1e9), dev), temp)]
        v1 = [x for _, x in series(rep, "vth%dn_%s" % (round(1e-6 * mul * 1e9), dev), temp)]
        i3 = [abs(x) for _, x in series(rep, "i300_" + dev, temp)]
        sl = [x for _, x in series(rep, "s_" + dev, temp)]
        rows[dev] = {"n_vth": len(v), "n_lni": len(i3), "pdk": pdk_sigmas(dev), "i300_mean_A": st.mean(i3) if i3 else None,
                     "vth100n_V": sigma_ci(v), "vth100n_mean_V": st.mean(v) if v else None, "vth1u_V": sigma_ci(v1),
                     "ln_i300": sigma_ci([math.log(x) for x in i3]), "S_mean_mV": st.mean(sl) if sl else None, "S_mV": sigma_ci(sl)}
    return rows, report_env(rep), len(rep["corners"]), os.path.basename(path)


def md_model_terms(rows):
    print("The model's own one-sigma terms for the oscillator's four geometries, `slope / sqrt(L·W·mult)` with L, W in µm, read from the")
    print("installed `sky130A` as `sim/pdk.json` resolves it. An edge geometry takes the bin it is the upper bound of.")
    print()
    print("| device | geometry | bin: L, W (µm) | σ(vth0) mV | σ(toxe)/toxe % | σ(voff) mV | σ(nfactor) |")
    print("|---|---|---|---|---|---|---|")
    for dev in ("h042", "h084", "p084", "p168", "n042", "n084"):
        pk = rows[dev]["pdk"]
        t = pk["terms"]
        print("| %s | %s | %.3g–%.3g, %.3g–%.3g | %.2f | %.2f | %.1f | %.3f |" % (
            dev, WHAT[dev][1], pk["lmin_um"], pk["lmax_um"], pk["wmin_um"], pk["wmax_um"],
            1e3 * t.get("vth0", {}).get("sigma", 0), 100 * t.get("toxe", {}).get("sigma", 0),
            1e3 * t.get("voff", {}).get("sigma", 0), t.get("nfactor", {}).get("sigma", 0)))
    print()


def md_devices(temp, res):
    if res is None:
        print("**Devices, %d °C**: report missing." % temp)
        print()
        return
    rows, env, n, base = res
    print("**Devices, %d °C** (`dev_mc_%s`, N = %d, ngspice %s, jobs %s). vth100n: Vgs at Id = 100 nA per parallel copy; vth1u: at 1 µA." % (
        temp, ttag(temp), n, env["ngspice"], env["job"]))
    print()
    print("| device | what | σ(vth100n) mV [95 % CI] | mean vth100n V | σ(vth1u) mV | σ(ln I at 0.30 V) [95 % CI] | mean I(0.30 V) A | S mean (sd) mV/dec |")
    print("|---|---|---|---|---|---|---|---|")
    for dev in DEVS:
        r = rows[dev]
        print("| %s | %s | %.2f [%.2f, %.2f] | %.3f | %.2f [%.2f, %.2f] | %s | %.3g | %.1f (%.1f) |" % (
            dev, WHAT[dev][0], r["vth100n_V"][0] * 1e3, r["vth100n_V"][1] * 1e3, r["vth100n_V"][2] * 1e3, r["vth100n_mean_V"],
            r["vth1u_V"][0] * 1e3, r["vth1u_V"][1] * 1e3, r["vth1u_V"][2] * 1e3, fmt(r["ln_i300"], "%.3f"),
            r["i300_mean_A"], r["S_mean_mV"], r["S_mV"][0]))
    print()
    print("Area controls at %d °C: σ(twice the area) / σ(once). Expected 1/√2 = 0.707 for every pair (each doubled device lands in a bin whose slopes are the same set)." % temp)
    print()
    print("| pair | σ ratio, vth100n [95 % CI] | σ ratio, ln I [95 % CI] |")
    print("|---|---|---|")
    for a, b in AREA_PAIRS:
        r1 = ratio_ci(rows[b]["vth100n_V"][0], rows[b]["n_vth"], rows[a]["vth100n_V"][0], rows[a]["n_vth"])
        r2 = ratio_ci(rows[b]["ln_i300"][0], rows[b]["n_lni"], rows[a]["ln_i300"][0], rows[a]["n_lni"])
        print("| %s → %s | %s | %s |" % (a, b, fmt(r1, "%.3f"), fmt(r2, "%.3f")))
    print()


def osc_run(temp, group, stem=None):
    path, rep = get_report(stem or ("osc_mc_%s_%s" % (group, ttag(temp))))
    if rep is None:
        return None
    f = dict(series(rep, "f_osc_hz", temp))
    fa = dict(series(rep, "f_avg_hz", temp))
    lf = {k: math.log(x) for k, x in f.items()}
    draws = {sample_index(c): c["monte_carlo"] for c in rep["corners"] if sample_index(c) in f}
    return {"path": path, "draws": draws, "f": f, "f_avg": fa, "lf": lf, "sigma": sigma_ci(list(lf.values())),
            "sigma_avg": sigma_ci([math.log(x) for x in fa.values()]), "n": len(rep["corners"]), "env": report_env(rep),
            "median_hz": st.median(f.values()) if f else None,
            "runtime_s": st.mean(c["runtime_s"] for c in rep["corners"] if c.get("runtime_s"))}


def nominal_hz(temp):
    """The no-mismatch frequency of the committed grid at tt / 1.80 V (measurements/subthreshold_records.jsonl)."""
    if os.path.exists(RECORDS):
        with open(RECORDS) as fh:
            for line in fh:
                r = json.loads(line)
                if r.get("record") == "osc_grid" and r.get("corner") == "tt" and r.get("vdd_V") == 1.8 and r.get("temp_C") == temp and r.get("f_osc_hz"):
                    return r["f_osc_hz"]
    return None


WINDOW = {-40: "`5n 400u`", 27: "`2n 80u`", 125: "`0.2n 3u`"}


def md_oscillator(temp, osc):
    print("**Oscillator, %d °C, tt / 1.80 V** (`osc_flat_tb.spice`, %s, f = 8 cycles between rising edges 3 and 11 of v(out) = 0.9 V;" % (
        temp, WINDOW[temp]))
    print("f_avg is a later window of the same sample). σ(ln f) is over the samples that oscillated, with the chi-square 95 % interval for that n.")
    print()
    print("| run | randomised instances | N | n(f) | median f Hz | σ(ln f) [95 % CI] | σ(ln f_avg) [95 % CI] | s per sample | ngspice / jobs |")
    print("|---|---|---|---|---|---|---|---|---|")
    for g in GROUPS:
        r = osc.get(g)
        if r is None:
            print("| %s | %s | report missing | | | | | | | |" % (g, WHO[g]))
            continue
        print("| %s | %s | %d | %d | %.4g | %s | %s | %.0f | %s / %s |" % (
            g, WHO[g],
            r["n"], len(r["f"]), r["median_hz"] or 0, fmt(r["sigma"]), fmt(r["sigma_avg"]), r["runtime_s"], r["env"]["ngspice"], r["env"]["job"] or "-"))
    print()


def md_contributions(temp, osc):
    full = osc.get("full")
    if full is None:
        return None
    parts = {g: osc[g]["sigma"][0] ** 2 for g in GROUPS[1:] if g in osc}
    tot = sum(parts.values())
    v = full["sigma"][0] ** 2
    out = {"full_var": v, "full_ci": (full["sigma"][1] ** 2, full["sigma"][2] ** 2), "parts": parts, "sum_var": tot}
    print("Contributions at %d °C, as σ²(ln f):" % temp)
    print()
    print("| σ² full [95 % CI] | σ² header | σ² pfet | σ² nfet | Σ groups | full − Σ | paired σ(ln f_full − ln f_header) |")
    hdr = osc.get("header")
    pair = ""
    if hdr is not None:
        common = sorted(set(full["lf"]) & set(hdr["lf"]))
        headers = [hdr["lf"][k] for k in common]
        residual = [full["lf"][k] - hdr["lf"][k] for k in common]
        s = sigma_ci(residual)
        out["paired_pn"] = {"n": len(common), "sigma": s}
        pair = "%s (n = %d)" % (fmt(s), len(common))
    print("| %.5f [%.5f, %.5f] | %s | %.5f | %+.5f | %s |" % (
        v, out["full_ci"][0], out["full_ci"][1],
        " | ".join(("%.5f" % parts[g]) if g in parts else "not run" for g in GROUPS[1:]), tot, v - tot, pair))
    if hdr is not None and len(common) >= 2:
        variance = st.variance(residual)
        twice_cov = 2 * st.covariance(headers, residual)
        out["paired_pn"].update(variance=variance, twice_covariance=twice_cov)
        print()
        print("On the %d shared draws, Var(ln f_full − ln f_header) = %.6f and twice its covariance "
              "with ln f_header = %+.6f." % (len(common), variance, twice_cov))
    if all(g in osc for g in GROUPS[1:]) and nominal_hz(temp):
        common = sorted(set.intersection(*(set(osc[g]["f"]) for g in GROUPS)))
        ln0 = math.log(nominal_hz(temp))
        res = [full["lf"][k] - ln0 - sum(osc[g]["lf"][k] - ln0 for g in GROUPS[1:]) for k in common]
        out["superposition"] = {"n": len(common), "sigma": sigma_ci(res), "f_nominal_hz": nominal_hz(temp)}
        print()
        print("First-order superposition on the %d samples common to all four runs (same seed, so the same draws): "
              "sd(ln f_full − Σ_g ln f_g + 2 ln f0) = %s against σ(ln f) full %s; f0 = %.4g Hz is the committed no-mismatch grid frequency." % (
                  len(common), fmt(out["superposition"]["sigma"]), fmt(full["sigma"]), nominal_hz(temp)))
    print()
    return out


def control_verdict(rep, request):
    """Check every requested measurement on every zero-mismatch draw before testing equality."""
    names = {m["name"] for m in request["measurements"]}
    n = request["monte_carlo"]["n"]
    corners = rep["corners"]
    if len(corners) != n or {sample_index(c) for c in corners} != set(range(n)):
        return "FAIL: expected %d distinct samples" % n
    values = {name: set() for name in names}
    for c in corners:
        if c["monte_carlo"]["mismatch_scale"] != 0 or c["status"] != "pass":
            return "FAIL: invalid control sample %s" % c["corner_id"]
        measurements = c["measurements"]
        if len(measurements) != len(names) or {m["name"] for m in measurements} != names:
            return "FAIL: incomplete measurement set in %s" % c["corner_id"]
        for m in measurements:
            value = m.get("value")
            if m["status"] != "pass" or type(value) not in (int, float) or not math.isfinite(value):
                return "FAIL: invalid %s in %s" % (m["name"], c["corner_id"])
            values[m["name"]].add(value)
    if any(len(v) != 1 for v in values.values()):
        return "FAIL: nonzero spread"
    return "all %d measurements are identical across the samples: PASS" % len(names)


def control_checks():
    for stem, label in (("dev_mc_control0", "device"), ("osc_mc_control0_t27", "oscillator")):
        path, rep = get_report(stem)
        if rep is None:
            print("**%s control** (`%s`, `mismatch_scale 0`): report missing." % (label, stem))
            print()
            continue
        request = load(os.path.join(HERE, "requests", stem + ".request.json"))
        env = report_env(rep)
        print("**%s control** (`%s`, `mismatch_scale 0`, %d samples, ngspice %s, job %s): %s." % (
            label, stem, len(rep["corners"]), env["ngspice"], env["job"] or "-", control_verdict(rep, request)))
        print()


def step_check(osc27):
    b = osc_run(27, "full", "osc_mc_full_t27_step10n")
    if b is None or osc27.get("full") is None:
        print("**Step check, 27 °C**: report missing.")
        print()
        return None
    a = osc27["full"]
    common = sorted(set(a["f"]) & set(b["f"]))
    if not common:
        print("**Step check, 27 °C**: no shared draws with frequencies (0 pairs).")
        print()
        return None
    for k in common:
        first, second = a["draws"][k], b["draws"][k]
        if (first["mismatch_scale"] != 1 or second["mismatch_scale"] != 1
                or first["mismatch_seed"] != second["mismatch_seed"]):
            print("**Step check, 27 °C**: mismatch settings or seeds differ at draw %d." % k)
            print()
            return None
    d = [b["lf"][k] - a["lf"][k] for k in common]
    print("**Step check, 27 °C, same seed**: `2n 80u` against the `sim/sensitivity` step `10n 500u`, over the %d samples common to both." % len(common))
    print()
    print("| quantity | value |")
    print("|---|---|")
    print("| sd(ln f_10n / f_2n), paired | %s |" % fmt(sigma_ci(d)))
    mean = st.mean(d)
    print("| mean(ln f_10n / f_2n) | %+.4f |" % mean)
    print("| largest abs(ln f_10n / f_2n) | %.4f |" % max(abs(x) for x in d))
    print("| σ(ln f), 2n/80u, common samples | %s |" % fmt(sigma_ci([a["lf"][k] for k in common])))
    print("| σ(ln f), 10n/500u, common samples | %s |" % fmt(sigma_ci([b["lf"][k] for k in common])))
    print()
    return {"n": len(common), "sigma_ratio": sigma_ci(d), "mean": mean}


def earlier():
    """sigma(ln f) of the committed records at tt / 1.80 V, recomputed with intervals."""
    out = {}
    fs = {}
    # (report shards, the temperature they are read at): sim/subthreshold/analyze.py reads mc_shards
    # at 27 C only -- its -40 C samples are the first, 80 us-window run that resolved 1 of 30
    for pat, temp in (("mc_shards/*.gz", 27), ("mc125_fast_shards/*.gz", 125), ("mc_cold_long_shards/*.gz", -40)):
        for f in sorted(glob.glob(os.path.join(OLD_RUNS, pat))):
            for c in load(f)["corners"]:
                if not c["corner_id"].startswith("tt/1.800V/") or corner_temp(c) != temp:
                    continue
                v = next((m.get("value") for m in c["measurements"] if m["name"] == "f_osc_hz"), None)
                if v:
                    fs.setdefault((temp, pat.split("/")[0]), []).append(v)
    rows = []
    for (temp, shard), xs in sorted(fs.items()):
        s = sigma_ci([math.log(x) for x in xs])
        eng = load(sorted(glob.glob(os.path.join(OLD_RUNS, shard + "/*.gz")))[0])["environment"].get("engine_version")
        rows.append(("sim/subthreshold `osc_subth_tb.spice`", {"mc_shards": "`2n 80u`", "mc125_fast_shards": "`0.2n 3u`",
                                                              "mc_cold_long_shards": "`5n 400u`"}[shard], temp, len(xs), s, eng))
        out[temp] = s + (len(xs),)
    p = os.path.join(OLD_SENS, "mc_osc_subth.json.gz")
    if os.path.exists(p):
        rep = load(p)
        fr = []
        for c in rep["corners"]:
            if c.get("process") != "tt":
                continue
            m = next((x for x in c["measurements"] if x["name"] == "t_rise"), None)
            t = (((m or {}).get("crossings") or {}).get("times") or [])[3:]
            if len(t) >= 6:
                fr.append((len(t) - 1) / (t[-1] - t[0]))
        s = sigma_ci([math.log(x) for x in fr])
        out["sens"] = s + (len(fr),)
        rows.append(("sim/sensitivity `tb_osc_subth.spice`", "`10n 500u`", 27, len(fr), s, rep["environment"].get("engine_version")))
    print("**Earlier records at tt / 1.80 V, σ(ln f) recomputed from the committed reports with the same interval.** Nothing below rewrites them.")
    print()
    print("| bench | step, window | T °C | n | σ(ln f) [95 % CI] | ngspice |")
    print("|---|---|---|---|---|---|")
    for r in rows:
        print("| %s | %s | %d | %d | %s | %s |" % (r[0], r[1], r[2], r[3], fmt(r[4]), r[5]))
    print()
    return out


def md_prediction(dev, osc):
    """First-order sigma(ln f) from the header's own sigma(ln I): 14 starved stages in series, each
    delay ~ 1/I_header, so sigma(ln f) = sigma(ln I) / sqrt(14); then the sigma of the sum of 14
    lognormal delays, which is larger because one slow stage holds the whole ring."""
    print("**First-order prediction.** The header is wired source-at-vdd, so its in-circuit bias is Vsb = 0 and |Vsg| = 0.30 V, the `h042` probe.")
    print("Linear: σ(ln f) = σ(ln I) / √14. Lognormal sum: σ of ln(Σ of 14 iid lognormal delays with that σ, 100 000 draws).")
    print()
    print("| T °C | σ(ln I) h042 [95 % CI] | linear σ/√14 | lognormal sum | simulated, header-only [95 % CI] | simulated, full [95 % CI] | full / linear |")
    print("|---|---|---|---|---|---|---|")
    out = {}
    for temp in TEMPS:
        runs = osc.get(temp) or {}
        h = runs.get("header", {}).get("sigma")
        f = runs.get("full", {}).get("sigma")
        ci = dev[temp][0]["h042"]["ln_i300"] if dev.get(temp) else None
        lin = ci[0] / math.sqrt(N_STAGES) if ci else None
        lns = lognorm_sum_sigma(ci[0]) if ci else None
        out[temp] = {"sigma_lni": ci, "linear": lin, "lognormal": lns, "header": h, "full": f}
        print("| %d | %s | %s | %s | %s | %s | %s |" % (
            temp, fmt(ci), "%.4f" % lin if ci else "n/a", "%.4f" % lns if ci else "n/a",
            fmt(h), fmt(f), "%.2f" % (f[0] / lin) if f and lin else "n/a"))
    print()
    print("Bias dependence of the same header: σ(ln I at 0.30 V) at Vsb 0.9 V / Vds 0.9 V and at Vsb 1.35 V / Vds 0.45 V, for reference only.")
    print()
    print("| T °C | h042b09 | h042b13 |")
    print("|---|---|---|")
    for temp in TEMPS:
        if dev.get(temp):
            print("| %d | %s | %s |" % (temp, fmt(dev[temp][0]["h042b09"]["ln_i300"]), fmt(dev[temp][0]["h042b13"]["ln_i300"])))
    print()
    return out


def append_records(dev, osc):
    """Append one summary record per (temperature, device run) and per (temperature, group); never rewrites."""
    now = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
    base = {"date_utc": now, "kind": "SIMULATED", "corner": "tt", "vdd_V": 1.8, "netlist": "design/osc_bank/osc_subth.spice"}
    lines = []
    for temp in TEMPS:
        if dev.get(temp):
            rows, env, _n, _base = dev[temp]
            summ = {}
            for d, r in rows.items():
                summ[d] = {k: v for k, v in r.items() if k != "pdk"}
                summ[d]["pdk_bin"] = r["pdk"]["bin"]
                summ[d]["pdk_terms"] = {k: y["sigma"] for k, y in r["pdk"]["terms"].items()}
            lines.append(dict(base, record="mismatch_model_check_device", temp_C=temp, environment=env,
                              testbench="sim/subthreshold/mismatch/dev_tb.spice",
                              request="sim/subthreshold/mismatch/requests/dev_mc_%s.request.json" % ttag(temp),
                              report="sim/subthreshold/mismatch/runs/dev_mc_%s.report.json.gz" % ttag(temp), devices=summ))
        for g in GROUPS:
            r = (osc.get(temp) or {}).get(g)
            if r:
                lines.append(dict(base, record="mismatch_model_check_osc", temp_C=temp, group=g, n=r["n"], n_oscillating=len(r["f"]),
                                  sigma_ln_f=r["sigma"], sigma_ln_f_avg=r["sigma_avg"], median_f_hz=r["median_hz"], environment=r["env"],
                                  monte_carlo={"seed": 20261105, "vary": "mismatch", "mismatch_scale": 1, "instances": g},
                                  testbench="sim/subthreshold/mismatch/osc_flat_tb.spice",
                                  report="sim/subthreshold/mismatch/runs/" + os.path.basename(r["path"])))
    with open(RECORDS, "a") as fo:
        for r in lines:
            fo.write(json.dumps(r) + "\n")
    print("appended %d records to %s" % (len(lines), RECORDS))


def main(argv):
    if "--selftest" in argv:
        return selftest()
    old = earlier()
    dev, osc, dec = {}, {}, {}
    for temp in TEMPS:
        dev[temp] = device_rows(temp)
        osc[temp] = {g: r for g, r in ((g, osc_run(temp, g)) for g in GROUPS) if r is not None}
        md_devices(temp, dev[temp])
    if dev.get(27):
        md_model_terms(dev[27][0])
    for temp in TEMPS:
        if osc[temp]:
            md_oscillator(temp, osc[temp])
            dec[temp] = md_contributions(temp, osc[temp])
    control_checks()
    step = step_check(osc.get(27, {}))
    pred = md_prediction(dev, osc)
    if "--append" in argv:
        append_records(dev, osc)
    return 0


def selftest():
    """The statistics against textbook values and synthetic data; exit 1 on any failure."""
    bad = []
    for p, k, want in ((0.975, 29, 45.722), (0.025, 29, 16.047), (0.5, 1, 0.454936), (0.95, 2, 5.991), (0.5, 100, 99.334)):
        got = chi2_ppf(p, k)
        if abs(got - want) > 2e-3 * want:
            bad.append("chi2_ppf(%g, %d) = %g, want %g" % (p, k, got, want))
    _, lo, hi = ratio_ci(0.21600684, 100, 0.24957263, 100)
    if abs(lo - 0.711) > 0.001 or abs(hi - 1.054) > 0.001:
        bad.append("ratio_ci for the 125 °C inverter pfet current")
    rng = random.Random(7)
    inside = 0
    trials = 400
    for _ in range(trials):
        s, lo, hi = sigma_ci([rng.gauss(0, 2.0) for _ in range(30)])
        inside += lo <= 2.0 <= hi
    if not 0.90 <= inside / trials <= 0.99:
        bad.append("sigma_ci coverage %.3f" % (inside / trials))
    if abs(sigma_ci([1.0, 2.0, 3.0, 4.0, 5.0, 6.0])[0] - math.sqrt(3.5)) > 1e-12:
        bad.append("sigma_ci sample sd")
    if abs(lognorm_sum_sigma(0.01) - 0.01 / math.sqrt(N_STAGES)) > 2e-4:
        bad.append("lognorm_sum_sigma does not reach the linear limit at small sigma")
    if not lognorm_sum_sigma(0.8) > 0.8 / math.sqrt(N_STAGES):
        bad.append("lognorm_sum_sigma below the linear value at large sigma (the sum is dominated by slow stages)")
    # the bin rule on a synthetic card: an edge value takes the bin it is the upper bound of
    models = {"a.0": {"lmin": "1.0e-07", "lmax": "1.5e-07", "wmin": "1.0e-07", "wmax": "1.0e-06"},
              "a.1": {"lmin": "1.5e-07", "lmax": "2.0e-07", "wmin": "1.0e-07", "wmax": "1.0e-06"},
              "a.2": {"lmin": "1.0e-07", "lmax": "1.5e-07", "wmin": "1.0e-06", "wmax": "2.0e-06"}}
    if bin_for(models, ["a.2", "a.1", "a.0"], 0.15, 0.5) != "a.0":
        bad.append("bin_for edge rule")
    if bin_for(models, ["a.2", "a.1", "a.0"], 0.15, 1.0) != "a.0" or bin_for(models, ["a.2", "a.1", "a.0"], 0.18, 1.5) is not None:
        bad.append("bin_for W edge / no bin")
    if bad:
        for b in bad:
            print("FAIL:", b)
        return 1
    print("analyze_mismatch.py selftest: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
