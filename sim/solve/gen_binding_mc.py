#!/usr/bin/env python3
"""Write the `klt sim` mismatch-MC requests for the three binding cells of rows 2-4 (issue #31).

    python3 -I sim/solve/gen_binding_mc.py            # binding set -> mc/requests/
    python3 -I sim/solve/gen_binding_mc.py --sized    # sized chunks -> mc/requests-sized/
    python3 -I sim/solve/gen_binding_mc.py --topup    # funded ss/sf top-up -> mc/requests-topup/

Binding cells (sim/solve/records/2026-11-05-rows1-4.md): row 2 at 1.98 V/27 C (all 5 corners),
row 3 at tt 1.62 V/-40 C, row 4 at ff 1.62 V/27 C. Same testbenches, mismatch_scale=1 (`mc_mm_switch=1`),
seed and windows as sim/sensitivity/gen_requests.py; only the cells and n change. SIMULATED requests;
submit with `klt sim --batch-set` (fleet), never hand-launched ngspice. The osc_subth cold cell has its own
longer-window request. Run-scoped n (host rule: scope the run, land it, file the remainder) is stated in the record.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
# `python3 -I` drops the script directory from sys.path, and the bare name `gen_requests` is ambiguous
# in the tree, so the cross-directory sibling is loaded by path via the shared sim/ helper.
sys.path.insert(0, os.path.join(HERE, ".."))
import _siblings  # noqa: E402

G = _siblings.load("sensitivity", "gen_requests")

# (process, vdd, temp_c, row)
CELLS = [(p, 1.98, 27) for p in G.PROCESS] + [("tt", 1.62, -40), ("ff", 1.62, 27)]
N = {"osc_hd": 30, "osc_nmos": 30, "osc_pmos": 30, "osc_wire": 30, "osc_subth": 10}
SPLIT_PER_CELL = ("osc_nmos", "osc_wire")
SUBTH_TRAN = {"warm": ("10n 500u", 300), "cold": ("10n 4m", 1800)}


def request(osc, cells, tran=None, timeout=None):
    tran0, cap = G.OSCS[osc]
    r = G.mc_request(osc, tran or G.MC_TRAN.get(osc, tran0), cap, cells, N[osc], timeout_s=timeout)
    r["netlist"] = "../../../sensitivity/osc/tb_%s.spice" % osc  # requests live in sim/solve/mc/requests/
    return r


def all_requests():
    out = {}
    for osc in G.OSCS:
        if osc in SPLIT_PER_CELL:  # the 7-unit jobs failed on the fleet (#31 record); one request per cell
            for c in CELLS:
                out["mc_bind_%s_%s_%gV_%gC.json" % (osc, c[0], c[1], c[2])] = request(osc, [c])
            continue
        if osc != "osc_subth":
            out["mc_bind_%s.json" % osc] = request(osc, CELLS)
            continue
        warm = [c for c in CELLS if c[2] == 27]
        cold = [c for c in CELLS if c[2] == -40]
        out["mc_bind_osc_subth_27C.json"] = request(osc, warm, *SUBTH_TRAN["warm"])
        out["mc_bind_osc_subth_-40C.json"] = request(osc, cold, *SUBTH_TRAN["cold"])
    return out


# --- sized campaign (issue #31, rev. 2026-11-06): n >= 183 (rows 2, 4) per binding cell, chunked ---------
# One request per (oscillator, cell, chunk) so an errored draw or a failed job loses one chunk only. Each
# chunk has its own seed (SIZED_SEED + 1000 * chunk) so chunks are independent draws and pool by concatenation
# (analyze.extract_mc appends per cell key). Requests live in sim/solve/mc/requests-sized/.
SIZED_SEED = 20261106
SIZED_CHUNK = 50
SIZED_CHUNKS = 4   # 4 x 50 = 200 >= 183 (rows 2, 4 sample-size verdict at as-of 1f3e1a7)


def sized_request(osc, cell, chunk, n=SIZED_CHUNK, seed=SIZED_SEED):
    cold = cell[2] < 0
    tran = timeout = None
    if osc == "osc_subth":
        tran, timeout = SUBTH_TRAN["cold" if cold else "warm"]
    r = request(osc, [cell], tran, timeout)
    r["monte_carlo"]["n"] = n
    r["monte_carlo"]["seed"] = seed + 1000 * chunk
    return r


def sized_requests(oscs=None, chunks=SIZED_CHUNKS, cells=None, n=SIZED_CHUNK,
                   prefix="mc_sized", make=sized_request):
    out = {}
    for osc in oscs or list(G.OSCS):
        for c in cells or CELLS:
            for k in range(chunks):
                out["%s_%s_%s_%gV_%gC_c%d.json" % (prefix, osc, c[0], c[1], c[2], k)] = make(osc, c, k, n)
    return out


def serialise(req):
    """Exact bytes of a request file as written by this generator."""
    return json.dumps(req, indent=2) + "\n"


def write_sized(d):
    """Write the sized request set into directory `d` (created if needed)."""
    os.makedirs(d, exist_ok=True)
    for name, req in sized_requests().items():
        with open(os.path.join(d, name), "w") as f:
            f.write(serialise(req))


# --- funded top-up (issue #31, operator ruling 2026-12-06): row 2 ss / sf only --------------------------------
# yield_samples.py pairs the k-th sample of every oscillator at a cell, so a top-up of one cell is a
# top-up of all five oscillators there. 4 x 50 per oscillator: with the 210 (osc_subth) / 230 (others)
# already pooled, 410 pairs per cell before errored draws -- 42 over the 368 klt yield asks for at
# yield 1.0. Fresh seed base (no earlier campaign's), + 1000 * chunk as in the sized set, so chunks are
# independent draws and pool by concatenation. Requests live in sim/solve/mc/requests-topup/.
TOPUP_SEED = 20261206
TOPUP_CELLS = [("ss", 1.98, 27), ("sf", 1.98, 27)]
TOPUP_CHUNKS = 4


def topup_request(osc, cell, chunk, n=SIZED_CHUNK):
    return sized_request(osc, cell, chunk, n, TOPUP_SEED)


def topup_requests(oscs=None, chunks=TOPUP_CHUNKS, cells=TOPUP_CELLS, n=SIZED_CHUNK):
    return sized_requests(oscs, chunks, cells, n, "mc_topup", topup_request)


def write_topup(d):
    """Write the funded top-up request set into directory `d` (created if needed)."""
    os.makedirs(d, exist_ok=True)
    for name, req in topup_requests().items():
        with open(os.path.join(d, name), "w") as f:
            f.write(serialise(req))


def write_all(d):
    """Write the binding request set into directory `d` (created if needed)."""
    os.makedirs(d, exist_ok=True)
    for name, req in all_requests().items():
        with open(os.path.join(d, name), "w") as f:
            f.write(serialise(req))


if __name__ == "__main__" and "--sized" in sys.argv:
    write_sized(os.path.join(HERE, "mc", "requests-sized"))
    sys.exit(0)

if __name__ == "__main__" and "--topup" in sys.argv:
    write_topup(os.path.join(HERE, "mc", "requests-topup"))
    sys.exit(0)

if __name__ == "__main__":
    write_all(os.path.join(HERE, "mc", "requests"))
