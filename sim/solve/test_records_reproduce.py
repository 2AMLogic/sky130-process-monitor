#!/usr/bin/env python3
"""Pinned-input reproduction check for the committed sim/solve outputs (issue #140).

Run: python3 -I sim/solve/test_records_reproduce.py

Post-processing only: every input here is a committed `klt sim` report, no simulator and no PDK are
needed, and nothing is simulated. SIMULATED evidence is re-derived, never regenerated in place --
each pipeline writes into a temp dir and is compared byte-for-byte with the committed file.

Why this exists
---------------
The records' own `Reproduce:` lines abbreviate their inputs as a glob over a reports directory
(`sim/sensitivity/records/reports/{grid,mc_osc}_*.json.gz`, `sim/solve/mc/reports{,-sized}/*.json.gz`).
Reports added to those directories afterwards match the same glob, so the obvious reading of a
reproduce line stops regenerating its record and a reader cannot tell a stale record from a wrong
input set (#140). The input sets below are therefore PINNED as explicit file lists: this module
contains no glob, so a new report landing in any of those directories cannot change its result.

The same pinned lists are quoted in a dated, appended note at the foot of each record; the records
themselves, and every committed JSON, are append-only evidence and are not edited.

Interpreter requirement (measured, #140)
----------------------------------------
`sim/solve/records/2026-11-05-rows1-4.json` is byte-reproducible only on CPython >= 3.12: it writes
`mc_pooled_sigma_lnf` at full float repr, CPython 3.12 changed `sum()` of floats to Neumaier
compensated summation (gh-100425), and two of its five sigmas move by 1 ULP on 3.10/3.11. No row
2/3/4 number changes. The record is evidence and is not regenerated to hide this; every workflow
under `.github/workflows/` that pins an interpreter runs 3.12, and
`test_ci_python_satisfies_every_min_python` keeps all of them there (#144). The samples files below
round to 6 decimals and reproduce on every version tried (3.10, 3.11, 3.12, 3.13).

Not covered here
----------------
`sim/solve/mc/RECORD-2026-11-06-item6.md` (the reduced-bank run). Its output was written to
`sim/solve/mc/samples-binding-cells.json` and then superseded at that path by the full-bank run of
`RECORD-2026-11-06-item6-full-bank.md`, so there is no committed file left to diff it against. Its
input set is still identified and pinned in that record's appended note; it reproduces the file as
committed at `63392bd`, which only `git show` can supply and a shallow CI checkout does not have.

The five pre-0005 samples outputs (`samples-binding-cells.json`, `samples-sized.json`,
`samples-sized-negctl-hd0.3.json`, `samples-sized-bank.json`, `samples-sized-bank-negctl-hd0.3.json`)
are likewise not re-derived here (#317): their row-4 negative-control arms were produced by a
`yield_samples.py` that injected the seeded defect on the one-point calibration draw as well, where
it cancelled exactly, and the post-0005 code cannot regenerate those bytes by design. They reproduce
with the `yield_samples.py` of any commit from `63392bd` to just before the 0005 change (`git show`
supplies it). Their nominal arms and their rows 2/3 control arms are byte-identical to the dated
2026-11-23 successors pinned below -- the semantics change touches only the row-4 control arm -- and
`sim/solve/mc/RECORD-2026-11-23-row4-negative-control.md` records that measured identity.
"""
import filecmp
import gzip
import json
import math
import os
import random
import re
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.dirname(HERE))
import _siblings  # noqa: E402

ANALYZE = "sim/sensitivity/analyze.py"
SOLVE = "sim/solve/solve.py"
YIELD_SAMPLES = "sim/solve/yield_samples.py"
OFFGRID = "sim/solve/offgrid.py"

R = "sim/sensitivity/records/reports"          # #8 grid / nominal-MC reports
B = "sim/solve/mc/reports"                     # #31 binding-cell MC reports
Z = "sim/solve/mc/reports-sized"               # #31 sized (chunked) binding-cell MC reports

# ---------------------------------------------------------------- pinned input sets
#
# Each list is the set the matching record's glob resolved to at the commit that wrote the record
# (`git ls-tree <commit> <dir>`), in the order that record's own command passes them -- the order
# matters, because `analyze.py extract-mc` pools same-cell samples by concatenation. For every list
# but GRID_5/MCNOM_5 that order is also the order the shell expands the glob in; those two are the
# rows 1-4 record's own order (hd, nmos, pmos, wire, subth), which is the issue's order rather than
# glob order (`... subth, wire`). The committed output is byte-identical either way.

# `{grid,mc_osc}_*.json.gz` at e57415f (2026-11-05), the rows 1-4 record.
GRID_5 = ["%s/grid_osc_%s.json.gz" % (R, o) for o in ("hd", "nmos", "pmos", "wire", "subth")]
MCNOM_5 = ["%s/mc_osc_%s.json.gz" % (R, o) for o in ("hd", "nmos", "pmos", "wire", "subth")]

# `grid_*.json.gz` / `mc_osc_*.json.gz` at f1026ec (2026-11-06), the full-bank item 6 record.
# `grid_osc_hd_5p.json.gz` / `mc_osc_hd_5p.json.gz` are a variant `analyze._osc_of` attributes to
# osc_hd; they were already in the directory and are part of this record's input set.
_SIX = ("hd", "hd_5p", "nmos", "pmos", "subth", "wire")
GRID_6 = ["%s/grid_osc_%s.json.gz" % (R, o) for o in _SIX]
MCNOM_6 = ["%s/mc_osc_%s.json.gz" % (R, o) for o in _SIX]

# `grid_*.json.gz` at 0930916 / 6d7a431 (2026-11-06), the sized item 6 records: the two off-nominal
# cold-margin grids landed in between. `mc_osc_*.json.gz` is unchanged from the full-bank record.
GRID_8 = ["%s/grid_osc_%s.json.gz" % (R, o) for o in
          ("hd", "hd_5p", "nmos", "pmos", "subth", "subth_sf_cold", "wire", "wire_sf_cold")]

# The nine reports of records/2026-11-14-osc-subth-gate-sizing.md section 1 (in that record's order:
# hd_5p BEFORE hd so the default-step osc_hd value wins; probe_wire_sf_relaxed after both wire grids),
# then the five single-cell cold reports of issue #277 (four long-window osc_subth grids -- sf/1.62 V
# with a 2 ms extraction window start on the fleet report -- and the relaxed-options
# osc_nmos probe). 225 of 225 coordinates resolve on this list, in the order of the full-table
# record's Inputs block. NOTE the order is neither GRID_5's nor GRID_8's.
_COLD2 = ("subth_ss_1.8V_-40C", "subth_ss_1.62V_-40C", "subth_sf_1.8V_-40C", "subth_sf_1.62V_-40C")
GRID_14 = (["%s/grid_osc_%s.json.gz" % (R, o) for o in
            ("hd_5p", "hd", "nmos", "pmos", "subth", "subth_sf_cold", "wire", "wire_sf_cold")]
           + ["%s/probe_wire_sf_relaxed.json.gz" % R]
           + ["%s/grid_osc_%s.json.gz" % (R, c) for c in _COLD2]
           + ["%s/probe_nmos_tt_relaxed.json.gz" % R])

# `sim/solve/mc/reports/*.json.gz` from f1026ec onwards: osc_hd / osc_pmos / osc_subth in one report
# each, osc_nmos / osc_wire one report per binding cell (the per-cell resubmission of that record).
_BIND_CELLS = ["ff_1.62V_27C", "ff_1.98V_27C", "fs_1.98V_27C", "sf_1.98V_27C",
               "ss_1.98V_27C", "tt_1.62V_-40C", "tt_1.98V_27C"]
MCBIND_18 = (["%s/mc_bind_osc_hd.json.gz" % B]
             + ["%s/mc_bind_osc_nmos_%s.json.gz" % (B, c) for c in _BIND_CELLS]
             + ["%s/mc_bind_osc_pmos.json.gz" % B,
                "%s/mc_bind_osc_subth_-40C.json.gz" % B,
                "%s/mc_bind_osc_subth_27C.json.gz" % B]
             + ["%s/mc_bind_osc_wire_%s.json.gz" % (B, c) for c in _BIND_CELLS])

# `sim/solve/mc/reports-sized/*.json.gz`: 4 chunks of n=50 per (oscillator, row-2/4 binding cell).
_SIZED_CELLS = [("ff", "1.62V", "27C"), ("ff", "1.98V", "27C"), ("fs", "1.98V", "27C"),
                ("sf", "1.98V", "27C"), ("ss", "1.98V", "27C"), ("tt", "1.98V", "27C")]


def _sized(oscs):
    return ["%s/mc_sized_osc_%s_%s_%s_%s_c%d.json.gz" % (Z, o, p, v, t, c)
            for o in oscs for (p, v, t) in _SIZED_CELLS for c in range(4)]


MCSIZED_SUBTH_24 = _sized(("subth",))                                  # at 0930916
MCSIZED_ALL_120 = _sized(("hd", "nmos", "pmos", "subth", "wire"))      # at 6d7a431

# `sim/solve/mc/reports-topup/*.json.gz`: the operator-funded row-2 ss/sf top-up of 2026-12-06 (issue #31),
# 4 chunks of n=50 per oscillator at each of the two cells, fresh seeds, pooled after the 120 sized chunks.
X = "sim/solve/mc/reports-topup"
_TOPUP_CELLS = [("sf", "1.98V", "27C"), ("ss", "1.98V", "27C")]


def _topup(oscs):
    return ["%s/mc_topup_osc_%s_%s_%s_%s_c%d.json.gz" % (X, o, p, v, t, c)
            for o in oscs for (p, v, t) in _TOPUP_CELLS for c in range(4)]


MCTOPUP_40 = _topup(("hd", "nmos", "pmos", "subth", "wire"))
# The two funded cells' bank draws are joined on the per-draw mismatch seed, not by pooled position.
_PAIR_FUNDED = "sf:1.98:27,ss:1.98:27"

# `offgrid_tt_osc_*.json.gz` at 8c53746 (2026-12-25), the PARTIAL tt off-grid record of issue #462: four
# oscillators, because the osc_nmos request was never admitted by the fleet. `offgrid.py` reads the model
# side (the ten GRID_5 / MCNOM_5 reports) itself by name; only the truth reports are its arguments. Its
# exit status is part of the evidence: 2, because osc_nmos has no control cell -- not because a control
# failed. The order is the record's own (hd, pmos, wire, subth).
_OFFGRID_TT_4 = ["%s/offgrid_tt_osc_%s.json.gz" % (R, o) for o in ("hd", "pmos", "wire", "subth")]
# The same tt set completed (issue #462, 2026-12-26): five reports once osc_nmos landed, exit 0.
_OFFGRID_TT_5 = ["%s/offgrid_tt_osc_%s.json.gz" % (R, o) for o in ("hd", "nmos", "pmos", "wire", "subth")]
# The ss and ff extension (issue #462, 2026-12-26), one corner per invocation; the order is the records'.
_OFFGRID_SS_5 = ["%s/offgrid_ss_osc_%s.json.gz" % (R, o) for o in ("hd", "nmos", "pmos", "wire", "subth")]
_OFFGRID_FF_5 = ["%s/offgrid_ff_osc_%s.json.gz" % (R, o) for o in ("hd", "nmos", "pmos", "wire", "subth")]
# The four-oscillator ff record, closed while the osc_nmos job was still queued for fleet capacity. It stays
# pinned beside its successor with its own command and exit status; the order is that record's.
_OFFGRID_FF_4 = ["%s/offgrid_ff_osc_%s.json.gz" % (R, o) for o in ("hd", "pmos", "wire", "subth")]

# ---------------------------------------------------------------- pinned outputs
#
# Each committed output maps to the exact command steps that regenerate it. A "@name" token is a
# temp-dir artifact; any other token containing "/" is a repo-relative path. The last step's "-o"
# artifact is the one compared with the committed file. Steps repeated across entries are identical
# tuples and are executed once.

_ROWS14 = [
    (ANALYZE, ["extract"] + GRID_5 + ["-o", "@freq_5.json"]),
    (ANALYZE, ["extract-mc"] + MCNOM_5 + ["-o", "@mcnom_5.json"]),
    (SOLVE, ["grade", "@freq_5.json", "@mcnom_5.json", "--json", "@rows1-4.json"]),
]
_SF_COLD_REPORT = "%s/grid_osc_subth_sf_1.62V_-40C.json.gz" % R
_ROWS14_FULL = [
    (ANALYZE, ["extract"] + GRID_14 + ["--window-start", _SF_COLD_REPORT, "0.002", "-o", "@freq_14.json"]),
    (ANALYZE, ["extract-mc"] + MCNOM_5 + ["-o", "@mcnom_5.json"]),
    (SOLVE, ["grade", "@freq_14.json", "@mcnom_5.json", "--json", "@rows1-4-fulltable.json"]),
]
_FULL_BANK = [
    (ANALYZE, ["extract"] + GRID_6 + ["-o", "@freq_6.json"]),
    (ANALYZE, ["extract-mc"] + MCNOM_6 + ["-o", "@mcnom_6.json"]),
    (ANALYZE, ["extract-mc"] + MCBIND_18 + ["-o", "@mcbind_18.json"]),
    (YIELD_SAMPLES, ["build", "@freq_6.json", "@mcnom_6.json", "@mcbind_18.json",
                     "-o", "@samples-binding-cells-2026-11-23.json"]),
]
_SIZED_COMMON = [
    (ANALYZE, ["extract"] + GRID_8 + ["-o", "@freq_8.json"]),
    (ANALYZE, ["extract-mc"] + MCNOM_6 + ["-o", "@mcnom_6.json"]),
]
_SIZED = _SIZED_COMMON + [
    (ANALYZE, ["extract-mc"] + MCBIND_18 + MCSIZED_SUBTH_24 + ["-o", "@mcbind_sized.json"]),
]
_SIZED_BANK = _SIZED_COMMON + [
    (ANALYZE, ["extract-mc"] + MCBIND_18 + MCSIZED_ALL_120 + ["-o", "@mcbind_sized_bank.json"]),
]
_SIZED_BANK_TOPUP = _SIZED_COMMON + [
    (ANALYZE, ["extract-mc"] + MCBIND_18 + MCSIZED_ALL_120 + MCTOPUP_40 + ["-o", "@mcbind_sized_bank_topup.json"]),
]

PINNED = {
    "sim/solve/records/2026-11-05-rows1-4.json": {
        "record": "sim/solve/records/2026-11-05-rows1-4.md",
        "steps": _ROWS14,
        # MEASURED (2026-11-13, #140), not a workaround: this record writes
        # `mc_pooled_sigma_lnf` at full float repr, and those values come out of
        # `sum()` over floats in `analyze.mc_sigmas`. CPython 3.12 changed `sum()`
        # of floats to Neumaier compensated summation (gh-100425), so on 3.10/3.11
        # the osc_pmos and osc_wire sigmas differ from the committed record in the
        # last ULP (0.006711570064586324 vs ...23, 0.0014583321231023284 vs ...86).
        # Every row 2/3/4 number in the record is unaffected. The record is
        # evidence and is NOT regenerated to paper over this; CI runs 3.12, and an
        # older interpreter skips this one check with the reason above.
        "min_python": (3, 12),
    },
    "sim/solve/records/2026-11-21-rows1-4-fulltable.json": {
        "record": "sim/solve/records/2026-11-21-rows1-4-fulltable.md",
        "steps": _ROWS14_FULL,
        # Same MEASURED 3.12 floor and for the same reason: the record writes the
        # same five mc_pooled_sigma_lnf values at full float repr from the same
        # MCNOM_5 inputs (verified identical to the 2026-11-05 record's), so the
        # 1-ULP sum() split applies to this record exactly as to that one.
        "min_python": (3, 12),
    },
    # The five samples outputs below are the dated 2026-11-23 regeneration of #317 / decision 0005
    # (row-4 negative control no longer cancels in the one-point calibration). Their pre-0005
    # predecessors stay committed as evidence but are no longer re-derivable by this code -- see
    # "Not covered here" above and sim/solve/mc/RECORD-2026-11-23-row4-negative-control.md.
    "sim/solve/mc/samples-binding-cells-2026-11-23.json": {
        "record": "sim/solve/mc/RECORD-2026-11-23-row4-negative-control.md",
        "steps": _FULL_BANK,
    },
    "sim/solve/mc/samples-sized-2026-11-23.json": {
        "record": "sim/solve/mc/RECORD-2026-11-23-row4-negative-control.md",
        "steps": _SIZED + [
            (YIELD_SAMPLES, ["build", "@freq_8.json", "@mcnom_6.json", "@mcbind_sized.json",
                             "-o", "@samples-sized-2026-11-23.json"]),
        ],
    },
    "sim/solve/mc/samples-sized-negctl-hd0.3-2026-11-23.json": {
        "record": "sim/solve/mc/RECORD-2026-11-23-row4-negative-control.md",
        "steps": _SIZED + [
            (YIELD_SAMPLES, ["build", "@freq_8.json", "@mcnom_6.json", "@mcbind_sized.json",
                             "--defect", "0.3", "-o", "@samples-sized-negctl-2026-11-23.json"]),
        ],
    },
    "sim/solve/mc/samples-sized-bank-2026-11-23.json": {
        "record": "sim/solve/mc/RECORD-2026-11-23-row4-negative-control.md",
        "steps": _SIZED_BANK + [
            (YIELD_SAMPLES, ["build", "@freq_8.json", "@mcnom_6.json", "@mcbind_sized_bank.json",
                             "-o", "@samples-sized-bank-2026-11-23.json"]),
        ],
    },
    "sim/solve/mc/samples-sized-bank-negctl-hd0.3-2026-11-23.json": {
        "record": "sim/solve/mc/RECORD-2026-11-23-row4-negative-control.md",
        "steps": _SIZED_BANK + [
            (YIELD_SAMPLES, ["build", "@freq_8.json", "@mcnom_6.json", "@mcbind_sized_bank.json",
                             "--defect", "0.3", "--defect-osc", "osc_hd",
                             "-o", "@samples-sized-bank-negctl-2026-11-23.json"]),
        ],
    },
    # The funded row-2 ss/sf top-up (RECORD-2026-12-06-item6-ss-sf-topup.md): the 152 paths above
    # followed by the 40 top-up reports, so only the two funded cells' arms grow.
    "sim/solve/mc/samples-sized-bank-topup-2026-12-06.json": {
        "record": "sim/solve/mc/RECORD-2026-12-06-item6-ss-sf-topup.md",
        "steps": _SIZED_BANK_TOPUP + [
            (YIELD_SAMPLES, ["build", "@freq_8.json", "@mcnom_6.json", "@mcbind_sized_bank_topup.json",
                             "--pair-by-seed", _PAIR_FUNDED, "-o", "@samples-sized-bank-topup-2026-12-06.json"]),
        ],
    },
    "sim/solve/mc/samples-sized-bank-topup-negctl-hd0.3-2026-12-06.json": {
        "record": "sim/solve/mc/RECORD-2026-12-06-item6-ss-sf-topup.md",
        "steps": _SIZED_BANK_TOPUP + [
            (YIELD_SAMPLES, ["build", "@freq_8.json", "@mcnom_6.json", "@mcbind_sized_bank_topup.json",
                             "--defect", "0.3", "--defect-osc", "osc_hd", "--pair-by-seed", _PAIR_FUNDED,
                             "-o", "@samples-sized-bank-topup-negctl-hd0.3-2026-12-06.json"]),
        ],
    },
    # The PARTIAL tt off-grid record (issue #462), kept as historical evidence next to its dated
    # successor. offgrid.py exits 2 on these four reports because osc_nmos has no control cell; the
    # JSON it writes on the way out is what is compared.
    "sim/solve/records/2026-12-25-offgrid-tt.json": {
        "record": "sim/solve/records/2026-12-25-offgrid-tt.md",
        "steps": [(OFFGRID, _OFFGRID_TT_4 + ["--json", "@offgrid-tt-partial.json"])],
        "exit": 2,
    },
    # The completed tt off-grid record (issue #462): the same four reports plus osc_nmos, exit 0.
    "sim/solve/records/2026-12-26-offgrid-tt.json": {
        "record": "sim/solve/records/2026-12-26-offgrid-tt.md",
        "steps": [(OFFGRID, _OFFGRID_TT_5 + ["--json", "@offgrid-tt-5.json"])],
    },
    # The ss and ff extension (issue #462). ss exits 2: the osc_subth control cell is out of tolerance
    # (the JSON carries `unvalidated` on every estimate that uses that ring). The four-report ff record
    # exits 2 only because osc_nmos has no control cell in those reports; its row 4 column is complete
    # (osc_nmos has no tt surface).
    "sim/solve/records/2026-12-26-offgrid-ss.json": {
        "record": "sim/solve/records/2026-12-26-offgrid-ss-ff.md",
        "steps": [(OFFGRID, _OFFGRID_SS_5 + ["--json", "@offgrid-ss.json"])],
        "exit": 2,
    },
    "sim/solve/records/2026-12-26-offgrid-ff.json": {
        "record": "sim/solve/records/2026-12-26-offgrid-ss-ff.md",
        "steps": [(OFFGRID, _OFFGRID_FF_4 + ["--json", "@offgrid-ff.json"])],
        "exit": 2,
    },
    # The completed ff record (issue #462): the same four reports plus osc_nmos once its report landed,
    # exit 0 -- every control cell is present and within tolerance. The four-report entry above is the
    # historical record and is not replaced by it.
    "sim/solve/records/2026-12-26-offgrid-ff-complete.json": {
        "record": "sim/solve/records/2026-12-26-offgrid-ff-complete.md",
        "steps": [(OFFGRID, _OFFGRID_FF_5 + ["--json", "@offgrid-ff-complete.json"])],
    },
}


# ---------------------------------------------------------------- runner

class _Pipelines:
    """Runs the pinned command steps into one shared temp dir, each distinct step at most once."""

    def __init__(self, tmp):
        self.tmp = tmp
        self.done = set()

    def _resolve(self, tok):
        if tok.startswith("@"):
            return os.path.join(self.tmp, tok[1:])
        if "/" in tok:
            return os.path.join(REPO, tok)
        return tok

    @staticmethod
    def _output_token(argv):
        """The artifact a step writes: `-o OUT` for analyze.py / yield_samples.py, `--json OUT`
        for solve.py grade."""
        for flag in ("-o", "--json"):
            if flag in argv:
                return argv[argv.index(flag) + 1]
        raise AssertionError("step names no output artifact: %r" % (argv,))

    def run(self, steps, expect=0):
        """Run every step; return the path of the artifact the last step writes. `expect` is the exit status
        every step must return (0 unless a record's own command exits otherwise on its pinned inputs)."""
        for script, argv in steps:
            key = (script, tuple(argv))
            if key in self.done:
                continue
            cmd = [sys.executable, "-I", os.path.join(REPO, script)] + [self._resolve(a) for a in argv]
            p = subprocess.run(cmd, cwd=REPO, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                               universal_newlines=True)
            if p.returncode != expect:
                raise AssertionError("step exited %d (expected %d): %s\n%s"
                                     % (p.returncode, expect, " ".join(cmd), p.stdout))
            self.done.add(key)
        return self._resolve(self._output_token(steps[-1][1]))


class ReproducePinnedRecords(unittest.TestCase):
    """Every committed output regenerates byte-identically from its pinned input list."""

    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.TemporaryDirectory(prefix="records-reproduce-")
        cls.pipelines = _Pipelines(cls._tmp.name)

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    def _check(self, committed):
        spec = PINNED[committed]
        need = spec.get("min_python")
        if need and sys.version_info[:2] < need:
            self.skipTest(
                "%s is byte-reproducible only on CPython >= %d.%d (running %d.%d): CPython 3.12 "
                "changed sum() of floats to compensated summation (gh-100425), which moves this "
                "record's full-precision mc_pooled_sigma_lnf by 1 ULP. See the note in %s. CI "
                "runs the required version, so this check is never skipped there."
                % ((committed,) + need + sys.version_info[:2] + (spec["record"],)))
        got = self.pipelines.run(spec["steps"], spec.get("exit", 0))
        want = os.path.join(REPO, committed)
        self.assertTrue(
            filecmp.cmp(got, want, shallow=False),
            "%s is no longer byte-identical to the output of the input list pinned in %s.\n"
            "Nothing committed may be regenerated to make this pass: either the pinned list is "
            "wrong, or a change to the post-processing code altered recorded evidence (#140)."
            % (committed, spec["record"]))

    def test_rows1_4_grade(self):
        self._check("sim/solve/records/2026-11-05-rows1-4.json")

    def test_settled_frequency_comes_from_the_windowed_fleet_report(self):
        with open(self.pipelines.run(_ROWS14_FULL[:1])) as f:
            frequency = json.load(f)
        windowed = [env for env in frequency["environment"] if "window_start_s" in env]
        self.assertEqual([(env["job_id"], env["window_start_s"]) for env in windowed],
                         [("klt-sim-a8f52ea96150", 0.002)])
        cell = [r for r in frequency["rows"] if (r["osc"], r["process"], r["vdd"], r["temp_c"])
                == ("osc_subth", "sf", 1.62, -40)][-1]
        self.assertEqual(cell["n_edges"], 32)
        self.assertEqual(cell["f_hz"], 404.4607878228849)

    def test_full_table_grade(self):
        self._check("sim/solve/records/2026-11-21-rows1-4-fulltable.json")

    def test_row3_binding_holdout_without_subthreshold(self):
        """Replay the same five-channel draws, dropping only osc_subth from the fit."""
        solve = _siblings.load("solve", "solve")
        with open(self.pipelines.run(_ROWS14_FULL[:1])) as f:
            table = solve.A.table(json.load(f)["rows"])
        with open(os.path.join(REPO, "sim/solve/records/2026-11-21-rows1-4-fulltable.json")) as f:
            grade = json.load(f)

        corner, voltage, temp = "ff", 1.8, 125
        cell = grade["row3"]["cells"]["125|ff|1.80"]
        bank = cell["oscillators"]
        self.assertEqual(bank, solve.OSCS)
        models = {(o, p): solve.vmodel(table, o, p, temp, voltage if p == corner else None, solve.VGRID)
                  for o in bank for p in solve.PROC}
        truth = {o: math.log(table[o, corner, voltage, temp]) for o in bank}
        sigma = solve.sigmas(table, grade["mc_pooled_sigma_lnf"], bank, corner, voltage, temp)
        rng = random.Random(f"{grade['seed']}|r3|{temp}|{corner}|{voltage}")
        draws = [{o: truth[o] + rng.gauss(0, sigma[o]) for o in bank}
                 for _ in range(grade["draws"] // 10)]

        for readings in (bank, [o for o in bank if o != "osc_subth"]):
            with self.subTest(readings=readings):
                _, estimate, fitted_corner = solve.solve_v(truth, models, sigma, readings, solve.VGRID)
                self.assertEqual(fitted_corner, corner)
                self.assertAlmostEqual(estimate - voltage, 0.028)
                errors = sorted(abs(solve.solve_v(draw, models, sigma, readings, solve.VGRID)[1] - voltage)
                                for draw in draws)
                self.assertAlmostEqual(errors[int(0.99 * len(errors))], 0.034)

    def test_samples_binding_cells(self):
        self._check("sim/solve/mc/samples-binding-cells-2026-11-23.json")

    def test_samples_sized(self):
        self._check("sim/solve/mc/samples-sized-2026-11-23.json")

    def test_samples_sized_negative_control(self):
        self._check("sim/solve/mc/samples-sized-negctl-hd0.3-2026-11-23.json")

    def test_samples_sized_bank(self):
        self._check("sim/solve/mc/samples-sized-bank-2026-11-23.json")

    def test_samples_sized_bank_negative_control(self):
        self._check("sim/solve/mc/samples-sized-bank-negctl-hd0.3-2026-11-23.json")

    def test_samples_sized_bank_topup(self):
        self._check("sim/solve/mc/samples-sized-bank-topup-2026-12-06.json")

    def test_samples_sized_bank_topup_negative_control(self):
        self._check("sim/solve/mc/samples-sized-bank-topup-negctl-hd0.3-2026-12-06.json")

    def test_partial_offgrid_tt_four_report_command_exits_2_with_identical_json(self):
        """The historical partial record (osc_nmos never run) still comes out byte-identical from its own
        four-report command, and that command still exits 2: the missing control cell, not a failed one."""
        self._check("sim/solve/records/2026-12-25-offgrid-tt.json")

    def test_offgrid_tt_five_reports(self):
        """The completed tt record: the same post-processing on all five oscillator reports, exit 0."""
        self._check("sim/solve/records/2026-12-26-offgrid-tt.json")

    def test_offgrid_ss_exits_2_on_the_out_of_tolerance_control(self):
        """The ss record: five reports, exit 2 because the osc_subth control cell is out of tolerance."""
        self._check("sim/solve/records/2026-12-26-offgrid-ss.json")

    def test_offgrid_ff_four_reports(self):
        """The four-oscillator ff record (osc_nmos not run): exit 2 for its one missing control cell, and the same
        bytes as before the osc_nmos report landed."""
        self._check("sim/solve/records/2026-12-26-offgrid-ff.json")

    def test_offgrid_ff_five_reports(self):
        """The completed ff record: the same post-processing once the osc_nmos report landed, exit 0 on five
        controls that are all present and within tolerance."""
        self._check("sim/solve/records/2026-12-26-offgrid-ff-complete.json")

    @staticmethod
    def _offgrid_record(name):
        with open(os.path.join(REPO, "sim/solve/records/2026-12-26-offgrid-%s.json" % name)) as f:
            return json.load(f)

    def test_tt_row4_worst_residual_is_outside_the_shared_control(self):
        """The two tt environments overlap only at the control, away from the largest residual."""
        def tt_points(report):
            with gzip.open(os.path.join(REPO, report)) as f:
                return {(c["supply_v"]["vdd"], c["temperature_c"]) for c in json.load(f)["corners"]
                        if c["process"] == "tt"}

        for grid, truth in zip(GRID_5, _OFFGRID_TT_5):
            self.assertEqual(tt_points(grid) & tt_points(truth), {(1.80, 27)}, truth)

        tt = self._offgrid_record("tt")
        self.assertFalse(tt["environment"]["consistent"])
        self.assertEqual([control["dlnf"] for control in tt["control"].values()], [0.0] * 5)
        self.assertEqual(len(tt["points"]), 12)
        worst = max(tt["points"], key=lambda p: abs(p["row4"]["dt_c"]))
        self.assertEqual((worst["vdd"], worst["temp_c"], worst["row4"]["dt_c"]), (1.71, 76, -2.5))

    def test_offgrid_ff_completion_moves_row_3_only(self):
        """Read from the two committed ff JSONs: adding the osc_nmos report fills its twelve cells and puts all
        five oscillators in the row 3 sets at 27 and 125 C, where two estimates move by one 2 mV search step and
        two do not. Nothing else moves: row 4 has no tt surface for osc_nmos, and at -40 C the row 3 set stays
        hd, pmos because osc_nmos lacks its tt 1.80 V / -40 C grid cell, so those entries equal the four-report
        record's."""
        four = self._offgrid_record("ff")
        five = self._offgrid_record("ff-complete")
        self.assertEqual(five["corner"], "ff")
        self.assertEqual(five["truth_reports"], [os.path.basename(p) for p in _OFFGRID_FF_5])
        self.assertEqual(five["model_reports"], four["model_reports"])
        self.assertTrue(five["control_all_within_tol"])
        for osc, c in five["control"].items():
            self.assertTrue(c["within_tol"], osc)
            self.assertLessEqual(abs(c["dlnf"]), five["control_tol_lnf"], osc)
        self.assertEqual(five["missing_cells"], [])
        nmos = [c for c in five["cells"] if c["osc"] == "osc_nmos"]
        self.assertEqual(len(nmos), 12)
        self.assertTrue(all(c["unit_status"] == "pass" and c["sim_lnf"] for c in nmos))
        self.assertEqual([(p["vdd"], p["temp_c"]) for p in five["points"]],
                         [(p["vdd"], p["temp_c"]) for p in four["points"]])

        def dv_mv(p):
            return round(1e3 * p["row3"]["dv_v"])

        moved = {}
        for p4, p5 in zip(four["points"], five["points"]):
            where = (p5["vdd"], p5["temp_c"])
            self.assertEqual(p4["row4"], p5["row4"], where)
            self.assertNotIn("unvalidated", p5["row4"], where)
            self.assertNotIn("unvalidated", p5["row3"], where)
            if p5["temp_c"] in (27, 125):
                self.assertEqual(p4["row3"]["oscillators"], ["osc_hd", "osc_pmos", "osc_wire", "osc_subth"], where)
                self.assertEqual(p5["row3"]["oscillators"],
                                 ["osc_hd", "osc_nmos", "osc_pmos", "osc_wire", "osc_subth"], where)
                self.assertEqual(p5["row3"]["corner_est"], "ff", where)
                self.assertAlmostEqual(p5["row3"]["dv_ff_known_v"], p5["row3"]["dv_v"], places=12, msg=where)
                moved[where] = (dv_mv(p4), dv_mv(p5))
            else:
                self.assertEqual(p4["row3"], p5["row3"], where)
        self.assertEqual(moved, {(1.71, 27): (-2, -2), (1.71, 125): (2, 2),
                                 (1.89, 27): (6, 4), (1.89, 125): (-8, -6)})
        self.assertEqual(four["control_row4"], five["control_row4"])
        self.assertEqual(four["row4_worst_dt_c"], five["row4_worst_dt_c"])
        self.assertAlmostEqual(five["row3_worst_dv_v"]["max_abs"], 0.006, places=12)
        self.assertEqual((five["row3_worst_dv_v"]["at"], five["row3_worst_dv_v"]["points"]), ("1.89 V 125 C", 6))
        self.assertEqual(five["recorded"], four["recorded"])

    def test_offgrid_records_flag_what_is_unvalidated_and_what_has_no_grid_baseline(self):
        """Read from the committed JSONs: the ss osc_subth control is out of tolerance and every ss estimate that
        uses that ring says so; the ss row 4 grid baseline is absent (the rows 1-4 record grades no ss cell); the
        tt and ff records carry no such flag."""
        load = self._offgrid_record
        ss = load("ss")
        self.assertFalse(ss["control"]["osc_subth"]["within_tol"])
        self.assertTrue(all(c["within_tol"] for o, c in ss["control"].items() if o != "osc_subth"))
        self.assertFalse(ss["control_all_within_tol"])
        self.assertEqual(ss["recorded"]["row4_systematic_err_c_ss"], {})
        self.assertIsNone(ss["recorded"]["row4_worst_systematic_err_c_ss"])
        self.assertEqual(len(ss["recorded"]["row3_systematic_err_v_ss"]), 9)
        reduced = [p for p in ss["points"] if p["temp_c"] == -40 and p["vdd"] == 1.71][0]["row4"]
        self.assertEqual(reduced["oscillators"], ["osc_hd", "osc_pmos", "osc_wire"])
        for p in ss["points"]:
            for row in ("row3", "row4"):
                uses = "osc_subth" in p[row].get("oscillators", [])
                self.assertEqual(p[row].get("unvalidated"), ["osc_subth"] if uses else None, (p["vdd"], p["temp_c"], row))
        self.assertEqual([(m["osc"], m["vdd"], m["temp_c"]) for m in ss["missing_cells"]], [("osc_subth", 1.71, -40)])
        for name in ("tt", "ff", "ff-complete"):
            r = load(name)
            for p in r["points"]:
                for row in ("row3", "row4"):
                    self.assertNotIn("unvalidated", p[row], (name, p["vdd"], p["temp_c"], row))
            self.assertNotIn("unvalidated", r["control_row4"])
        self.assertEqual(load("ff")["recorded"]["row4_worst_systematic_err_c_ff"], 16.0)

    @staticmethod
    def _measurements(committed):
        with open(os.path.join(REPO, committed)) as f:
            return {m["name"]: m for m in json.load(f)["measurements"]}

    def test_topup_reaches_368_valid_pairs_at_the_two_funded_cells_only(self):
        """The funded top-up grows exactly the row-2 ss/sf arms, each to >= 368 valid (non-null) paired
        draws -- the count `klt yield` asks for at yield 1.0 -- and leaves every other arm intact: the
        tt/ff/fs, row-3 and row-4 arms are the bank file's, unchanged, so no unfunded cell moved."""
        old = self._measurements("sim/solve/mc/samples-sized-bank-2026-11-23.json")
        new = self._measurements("sim/solve/mc/samples-sized-bank-topup-2026-12-06.json")
        self.assertEqual(sorted(new), sorted(old))
        for name, m in new.items():
            if name in ("row2_margin_ss", "row2_margin_sf"):
                valid = sum(s is not None for s in m["samples"])
                self.assertGreaterEqual(valid, 368, name)
                self.assertGreater(len(m["samples"]), len(old[name]["samples"]), name)
            else:
                self.assertEqual(m, old[name], name)


    def test_funded_cells_use_one_mismatch_seed_per_trial(self):
        """Each bank trial at ss / sf is five readings of ONE draw (PR #406 review): the pooled
        oscillators have unequal counts (the binding run gave osc_subth 10 draws and the others 30), so
        a positional pairing mixes seeds. Recomputed here from the extracted reports, independently of
        yield_samples: the trials are the seeds common to all five oscillators, in the first
        oscillator's order, and the committed row-2 arm is null exactly where a draw errored."""
        steps = PINNED["sim/solve/mc/samples-sized-bank-topup-2026-12-06.json"]["steps"]
        with open(self.pipelines.run(steps[:-1])) as f:
            mc = json.load(f)
        oscs = ["osc_hd", "osc_nmos", "osc_pmos", "osc_subth", "osc_wire"]
        meas = self._measurements("sim/solve/mc/samples-sized-bank-topup-2026-12-06.json")
        for proc in ("ss", "sf"):
            keys = ["%s|%s|1.98|27" % (o, proc) for o in oscs]
            seeds = {k: mc["mismatch_seeds"][k] for k in keys}
            freqs = {k: dict(zip(seeds[k], mc["samples"][k])) for k in keys}
            for k in keys:
                self.assertEqual(len(set(seeds[k])), len(seeds[k]), "repeated seed in " + k)
                self.assertTrue(all(isinstance(x, int) for x in seeds[k]), k)
            common = set.intersection(*(set(seeds[k]) for k in keys))
            trials = [x for x in seeds[keys[0]] if x in common]
            self.assertEqual(len(trials), 410, proc)
            self.assertEqual(
                [i for i, x in enumerate(trials) if any(not freqs[k][x] for k in keys)],
                [i for i, x in enumerate(meas["row2_margin_" + proc]["samples"]) if x is None], proc)
            self.assertEqual(len(meas["row2_margin_" + proc]["samples"]), len(trials), proc)

    def test_provenance_engine_label_follows_the_input_reports(self):
        """The 2026-11-23 files' inputs are all ngspice-46; the top-up files add 40 ngspice-47 reports."""
        def rng(path):
            with open(os.path.join(REPO, path)) as f:
                return json.load(f)["provenance"]["rng"]
        self.assertTrue(rng("sim/solve/mc/samples-sized-bank-2026-11-23.json").startswith("ngspice-46 mismatch MC"))
        for name in ("samples-sized-bank-topup-2026-12-06", "samples-sized-bank-topup-negctl-hd0.3-2026-12-06"):
            self.assertTrue(rng("sim/solve/mc/%s.json" % name).startswith("ngspice-46 and ngspice-47 mismatch MC"))
            with open(os.path.join(REPO, "sim/solve/mc/yield-%s.json" % name.replace("samples-", "", 1))) as f:
                self.assertEqual(json.load(f)["source"]["provenance"]["rng"], rng("sim/solve/mc/%s.json" % name))


class PinnedListsAreLiteral(unittest.TestCase):
    """The pinned lists are explicit files: a report landing in a reports directory cannot move them."""

    def test_no_glob_in_any_pinned_input(self):
        for committed, spec in PINNED.items():
            for script, argv in spec["steps"]:
                for tok in argv:
                    self.assertNotRegex(tok, r"[*?\[]", "%s: glob in a pinned input: %r"
                                        % (committed, tok))

    def test_every_pinned_input_exists(self):
        for committed, spec in PINNED.items():
            self.assertTrue(os.path.exists(os.path.join(REPO, committed)), committed)
            self.assertTrue(os.path.exists(os.path.join(REPO, spec["record"])), spec["record"])
            for script, argv in spec["steps"]:
                self.assertTrue(os.path.exists(os.path.join(REPO, script)), script)
                for tok in argv:
                    if tok.startswith("@") or "/" not in tok:
                        continue
                    self.assertTrue(os.path.exists(os.path.join(REPO, tok)),
                                    "%s: pinned input is missing: %s" % (committed, tok))

    def test_ci_python_satisfies_every_min_python(self):
        """EVERY CI workflow must run an interpreter that can actually execute every pinned check.

        Structural, not advisory: lowering `python-version` in any workflow below the version a
        record reproduces on would otherwise turn a byte-identity gate into a silent skip. The
        floor is repo-wide rather than per-workflow on purpose (#144): the workflow that runs the
        byte-identity check today is not the only one that grades hash-bound evidence, so one
        declared minimum spares the next full-repr float from rediscovering the 3.10-vs-3.12 split
        in whichever workflow happens to produce it.
        """
        need = max([s["min_python"] for s in PINNED.values() if "min_python" in s] or [(0, 0)])
        wf_dir = os.path.join(REPO, ".github", "workflows")
        names = sorted(n for n in os.listdir(wf_dir) if n.endswith((".yml", ".yaml")))
        self.assertTrue(names, "no workflow files in %s" % wf_dir)
        pinned_anywhere = []
        for name in names:
            with open(os.path.join(wf_dir, name)) as f:
                found = re.findall(r'python-version:\s*"?([0-9]+)\.([0-9]+)"?', f.read())
            # A workflow that pins no interpreter is not a violation: it runs no Python, or takes
            # the runner default, and there is no pin to lower. Only pins are constrained.
            for major, minor in found:
                pinned_anywhere.append(name)
                self.assertGreaterEqual(
                    (int(major), int(minor)), need,
                    "%s pins Python %s.%s, below the %d.%d a pinned record needs (#140, #144)"
                    % ((name, major, minor) + need))
        self.assertTrue(pinned_anywhere,
                        "no workflow in %s pins a python-version, so this floor is unenforced"
                        % wf_dir)

    def test_pinned_list_sizes(self):
        """The counts the record notes quote, so a silently shortened list fails here too."""
        self.assertEqual((len(GRID_5), len(MCNOM_5)), (5, 5))
        self.assertEqual((len(GRID_6), len(MCNOM_6), len(GRID_8), len(GRID_14)), (6, 6, 8, 14))
        self.assertEqual(len(MCBIND_18), 18)
        self.assertEqual((len(MCSIZED_SUBTH_24), len(MCSIZED_ALL_120), len(MCTOPUP_40)), (24, 120, 40))


if __name__ == "__main__":
    unittest.main()
