#!/usr/bin/env python3
"""Hermetic tests for the off-grid comparison (issue #462): synthetic surfaces only, no fleet report, no
simulator, no PDK. Run: python3 -I sim/solve/test_offgrid.py"""
import contextlib
import gzip
import io
import json
import math
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import _siblings  # noqa: E402

O = _siblings.load("solve", "offgrid")
S = O.S

MC = {o: 0.003 for o in S.OSCS}
PSHIFT = {"tt": 0.0, "ff": 0.2, "ss": -0.2, "sf": 0.05, "fs": -0.05}


def quadratic(k, v, t):
    """Inside the model family (quadratic in V and in T): interpolation is exact."""
    return (1.0 + 0.1 * k) * v - (0.002 + 0.001 * k) * t + 1e-6 * t * t


def curved(k, v, t):
    """Strongly curved: exponential in T, steep in V. A 3-point quadratic cannot follow it."""
    return (1.0 + 0.1 * k) * math.exp((t + 40) / 45.0) * 0.1 + math.exp((v - 1.6) * (8 + k)) * 0.2


def synth(surface, dead=(), proc="tt"):
    """A full five-corner grid table and the off-grid rows of a die at `proc` on the same surface: the
    corner is a pure multiplicative shift per oscillator, so a die's own calibration cancels it exactly."""
    def f(k, p, v, t):
        return math.exp(18.0 + surface(k, v, t) + PSHIFT[p] * (1 + 0.3 * k))

    tab = {(o, p, v, t): f(k, p, v, t)
           for k, o in enumerate(S.OSCS) for p in S.PROC for v in S.VDD for t in S.TEMP}
    rows = [{"osc": o, "process": proc, "vdd": v, "temp_c": t, "n_edges": 2 if (o, v, t) in dead else 400,
             "f_hz": None if (o, v, t) in dead else f(k, proc, v, t)}
            for k, o in enumerate(S.OSCS) for v, t in O.POINTS + [O.CONTROL]]
    return tab, rows


class OffGrid(unittest.TestCase):
    def test_points(self):
        self.assertEqual(len(O.POINTS), 12)
        self.assertNotIn(O.CONTROL, O.POINTS)
        for v, t in O.POINTS:
            self.assertFalse(v in S.VDD and t in S.TEMP, (v, t))

    def test_surface_in_model_family_has_no_interpolation_error(self):
        r = O.compare(synth(quadratic)[0], MC, synth(quadratic)[1])
        for c in r["cells"]:
            self.assertAlmostEqual(c["row4_err_lnf"], 0.0, places=9)
        self.assertLess(r["row3_worst_dv_v"]["max_abs"], 0.0021)   # one 2 mV search step
        self.assertLess(r["row4_worst_dt_c"]["max_abs"], 0.51)     # one 0.5 C search step
        self.assertTrue(all(c["within_tol"] for c in r["control"].values()))

    def test_negative_control_curved_surface_shows_large_error(self):
        tab, rows = synth(curved)
        r = O.compare(tab, MC, rows)
        self.assertGreater(max(abs(c["row4_err_lnf"]) for c in r["cells"]), 0.1)
        self.assertGreater(r["row3_worst_dv_v"]["max_abs"], S.BOUNDS["row3_V"][1])
        self.assertGreater(r["row4_worst_dt_c"]["max_abs"], S.BOUNDS["row4_T"][1])

    def test_row3_has_no_model_at_off_grid_t(self):
        tab, rows = synth(quadratic)
        r = O.compare(tab, MC, rows)
        for p in r["points"]:
            self.assertEqual(p["row3"]["gradable"], p["temp_c"] in S.TEMP)
        for c in r["cells"]:
            self.assertEqual(c["row3_model_lnf"] is None, c["temp_c"] not in S.TEMP)

    def test_cell_without_frequency_is_listed_and_not_filled(self):
        dead = (("osc_subth", 1.71, -40),)
        tab, rows = synth(quadratic, dead)
        r = O.compare(tab, MC, rows)
        self.assertEqual([(m["osc"], m["vdd"], m["temp_c"]) for m in r["missing_cells"]], list(dead))
        cell = [c for c in r["cells"] if (c["osc"], c["vdd"], c["temp_c"]) == dead[0]][0]
        self.assertIsNone(cell["sim_lnf"])
        self.assertIsNone(cell["row4_err_lnf"])
        p = [p for p in r["points"] if (p["vdd"], p["temp_c"]) == (1.71, -40)][0]
        for row in ("row3", "row4"):
            self.assertNotIn("osc_subth", p[row]["oscillators"])
            self.assertEqual(p[row]["dropped_no_frequency"], ["osc_subth"])

    def test_point_with_fewer_than_two_frequencies_is_not_gradable(self):
        dead = tuple((o, 1.71, -6.5) for o in S.OSCS[1:])
        tab, rows = synth(quadratic, dead)
        r = O.compare(tab, MC, rows)
        p = [p for p in r["points"] if (p["vdd"], p["temp_c"]) == (1.71, -6.5)][0]
        self.assertEqual(p["row4"]["oscillators"], ["osc_hd"])
        self.assertFalse(p["row4"]["gradable"])
        self.assertNotIn("dt_c", p["row4"])
        self.assertEqual(r["row4_worst_dt_c"]["points"], 11)

    def test_control_detects_a_shifted_rerun(self):
        tab, rows = synth(quadratic)
        for row in rows:
            row["f_hz"] *= 1.01
        r = O.compare(tab, MC, rows)
        self.assertFalse(any(c["within_tol"] for c in r["control"].values()))
        self.assertFalse(r["control_all_within_tol"])
        self.assertNotEqual(r["control_row4"]["dt_c"], 0.0)   # a shifted rerun shows up as a dT at the grid cell

    def test_control_cell_through_row4_is_zero_for_a_faithful_rerun(self):
        tab, rows = synth(quadratic)
        r = O.compare(tab, MC, rows)
        self.assertTrue(r["control_all_within_tol"])
        self.assertEqual(r["control_row4"]["dt_c"], 0.0)
        self.assertNotIn("unvalidated", r["control_row4"])

    def test_control_out_of_tolerance_flags_every_estimate_that_uses_the_oscillator(self):
        """One oscillator's control off by 1 %: every estimate whose set includes it is still computed and
        carries `unvalidated` naming it; estimates without it carry no such key."""
        tab, rows = synth(quadratic, proc="ss")
        for row in rows:
            if row["osc"] == "osc_subth":
                row["f_hz"] *= 1.01
        r = O.compare(tab, MC, rows, proc="ss")
        self.assertEqual([o for o, c in r["control"].items() if not c["within_tol"]], ["osc_subth"])
        self.assertFalse(r["control_all_within_tol"])
        self.assertEqual(r["control_row4"]["unvalidated"], ["osc_subth"])
        for p in r["points"]:
            for row in ("row3", "row4"):
                q = p[row]
                uses = "osc_subth" in q.get("oscillators", [])
                self.assertEqual(q.get("unvalidated"), ["osc_subth"] if uses else None, (p["vdd"], p["temp_c"], row))
                if "why" not in q:   # attempted estimates stay gradable; row 3 has no model at off-grid T
                    self.assertTrue(q["gradable"], (p["vdd"], p["temp_c"], row))

    def test_no_unvalidated_key_when_no_estimate_uses_a_failed_control(self):
        """An oscillator absent from every estimate's set (here: no frequency anywhere) fails its own
        control and flags nothing else -- the shape of the partial four-report tt record."""
        dead = tuple(("osc_nmos", v, t) for v, t in O.POINTS + [O.CONTROL])
        tab, rows = synth(quadratic, dead)
        r = O.compare(tab, MC, rows)
        self.assertEqual([o for o, c in r["control"].items() if not c["within_tol"]], ["osc_nmos"])
        self.assertNotIn("unvalidated", r["control_row4"])
        for p in r["points"]:
            for row in ("row3", "row4"):
                self.assertNotIn("unvalidated", p[row], (p["vdd"], p["temp_c"], row))

    def test_environment_report_flags_a_different_pdk_or_engine(self):
        def env(osc, pdk="open_pdks x", ng=("ngspice-46",)):
            return {"oscillator": osc, "report": "/r/%s.json.gz" % osc, "job_id": "j", "engine_version": "46",
                    "runner_pdk": pdk, "runner_ngspice": ng}

        self.assertTrue(O.environment_report([env("osc_hd")], [env("osc_hd")])["consistent"])
        self.assertFalse(O.environment_report([env("osc_hd")], [env("osc_hd", pdk="open_pdks y")])["consistent"])
        self.assertFalse(O.environment_report([env("osc_hd")], [env("osc_hd", ng=("ngspice-47",))])["consistent"])

    def test_recorded_reference_quotes_the_rows14_record(self):
        r = O.recorded_reference()
        self.assertEqual(len(r["row3_systematic_err_v_tt"]), 9)
        self.assertEqual(len(r["row4_systematic_err_c_tt"]), 9)
        self.assertEqual(r["row3_worst_systematic_err_v_tt"], max(abs(x) for x in r["row3_systematic_err_v_tt"].values()))
        self.assertEqual(r["row4_worst_systematic_err_c_tt"], max(abs(x) for x in r["row4_systematic_err_c_tt"].values()))
        # the p99 values carry noise, so they are not below the noise-free worst
        self.assertGreaterEqual(r["worst_p99_with_noise"]["row3_abs_err_v"], r["row3_worst_systematic_err_v_tt"])
        self.assertGreaterEqual(r["worst_p99_with_noise"]["row4_abs_err_c"], r["row4_worst_systematic_err_c_tt"])


class NonTtCorner(unittest.TestCase):
    """ss and ff dies: row 4 must calibrate on the die's OWN corner reading, never on tt's."""

    def test_row4_uses_the_dies_own_calibration_and_the_tt_surface(self):
        for proc in ("ss", "ff"):
            tab, rows = synth(quadratic, proc=proc)
            r = O.compare(tab, MC, rows, proc=proc)
            self.assertEqual(r["corner"], proc)
            self.assertTrue(r["control_all_within_tol"], proc)
            for c in r["cells"]:
                self.assertAlmostEqual(c["row4_err_lnf"], 0.0, places=9, msg=(proc, c))
            self.assertLess(r["row4_worst_dt_c"]["max_abs"], 0.51, proc)
            self.assertEqual(r["control_row4"]["dt_c"], 0.0, proc)

    def test_substituting_the_tt_calibration_reading_fails_the_non_tt_estimate(self):
        """Negative control for the test above: with tt's 1.80 V / 27 C reading sitting where the ss die's
        own calibration cell is read from, the same call is wrong by far more than the row 4 bound."""
        tab, rows = synth(quadratic, proc="ss")
        poison = dict(tab)
        for o in S.OSCS:
            poison[(o, "ss",) + O.CONTROL] = tab[(o, "tt",) + O.CONTROL]
        r = O.compare(poison, MC, rows, proc="ss")
        self.assertGreater(r["row4_worst_dt_c"]["max_abs"], S.BOUNDS["row4_T"][1])
        self.assertFalse(r["control_all_within_tol"])

    def test_row4_bank_needs_the_dies_own_calibration_cell(self):
        tab, _ = synth(quadratic, proc="ss")
        self.assertEqual(O.row4_bank(tab, MC, "ss"), O.row4_bank(tab, MC, "tt"))
        hole = dict(tab)
        hole[("osc_wire", "ss",) + O.CONTROL] = None
        self.assertNotIn("osc_wire", O.row4_bank(hole, MC, "ss"))
        self.assertIn("osc_wire", O.row4_bank(hole, MC, "tt"))

    def test_row3_is_graded_with_the_corner_unknown_at_a_non_tt_corner(self):
        tab, rows = synth(quadratic, proc="ff")
        r = O.compare(tab, MC, rows, proc="ff")
        self.assertLess(r["row3_worst_dv_v"]["max_abs"], 0.0021)
        for p in r["points"]:
            if not p["row3"]["gradable"]:
                continue
            self.assertEqual(p["row3"]["corner_est"], "ff")
            self.assertEqual(p["row3"]["dv_ff_known_v"], p["row3"]["dv_v"])
            self.assertNotIn("dv_tt_known_v", p["row3"])

    def test_recorded_reference_is_quoted_per_corner_and_marks_an_ungraded_row(self):
        ss = O.recorded_reference("ss")
        self.assertEqual(len(ss["row3_systematic_err_v_ss"]), 9)
        self.assertEqual(ss["row4_systematic_err_c_ss"], {})          # the record graded no ss row 4 cell
        self.assertIsNone(ss["row4_worst_systematic_err_c_ss"])
        self.assertNotIn("row4_systematic_err_c_tt", ss)
        ff = O.recorded_reference("ff")
        self.assertEqual((len(ff["row3_systematic_err_v_ff"]), len(ff["row4_systematic_err_c_ff"])), (9, 9))
        self.assertEqual(ff["row4_worst_systematic_err_c_ff"], 16.0)

    def test_single_corner_refuses_mixed_or_empty_rows(self):
        self.assertEqual(O.single_corner([{"process": "ss"}]), "ss")
        with self.assertRaises(ValueError):
            O.single_corner([{"process": "ss"}, {"process": "ff"}])
        with self.assertRaises(ValueError):
            O.single_corner([])


def truth_report(rows, bench):
    """A synthetic `klt sim` report of the off-grid cells of one oscillator on bench `bench`."""
    corners = [{"process": r["process"], "supply_v": {"vdd": r["vdd"]}, "temperature_c": r["temp_c"],
                "status": "pass",
                "measurements": [{"crossings": {"times": [(k + 1) / r["f_hz"] for k in range(30)]}}]}
               for r in rows]
    return {"netlist": {"path": bench, "scope": "repo"}, "corners": corners, "environment": {}}


def write_report(path, rep):
    """Write `rep` as plain JSON, or gzip-compressed when the name ends in .gz."""
    with (gzip.open(path, "wt") if path.endswith(".gz") else open(path, "w")) as f:
        json.dump(rep, f)


class TruthProvenance(unittest.TestCase):
    """The driver takes each truth report's frequencies and its bench path from ONE decode (issue #477):
    a report replaced during a run cannot pair one version's frequencies with the other's path."""

    BENCH = "sim/sensitivity/osc/tb_%s.spice"
    LATER = "sim/sensitivity/osc/rerun/tb_osc_hd.spice"

    def _main(self, tmp, after_decode=None):
        """O.main over synthetic reports of the quadratic surface: one per oscillator in S.OSCS order
        (osc_hd plain JSON, the rest gzipped), then a second, later osc_hd report. `after_decode(path,
        report)` runs after each real decode. Returns (exit status, JSON written, paths decoded, paths
        supplied)."""
        tab, rows = synth(quadratic)
        cells = {}
        for r in rows:
            cells.setdefault(r["osc"], []).append(r)
        hd, *rest = S.OSCS
        spec = [(os.path.join(tmp, "offgrid_tt_osc_%s.json" % hd), hd, self.BENCH % hd)]
        spec += [(os.path.join(tmp, "offgrid_tt_osc_%s.json.gz" % o), o, self.BENCH % o) for o in rest]
        spec.append((os.path.join(tmp, "offgrid_tt_osc_%s.json.gz" % hd), hd, self.LATER))
        for p, o, b in spec:
            write_report(p, truth_report(cells[o], b))

        real, decodes = O.A._load, []

        def load(p):
            rep = real(p)
            decodes.append(p)
            if after_decode:
                after_decode(p, rep)
            return rep

        paths = [p for p, _, _ in spec]
        out = os.path.join(tmp, "out.json")
        with mock.patch.object(O, "pinned_model", return_value=(tab, MC, [])), \
                mock.patch.object(O.A, "_load", load), contextlib.redirect_stdout(io.StringIO()):
            rc = O.main(["offgrid.py"] + paths + ["--json", out])
        with open(out) as f:
            return rc, json.load(f), decodes, paths

    def test_each_truth_report_is_decoded_once_and_the_later_report_keeps_its_bench(self):
        with tempfile.TemporaryDirectory() as tmp:
            rc, r, decodes, paths = self._main(tmp)
        self.assertEqual(rc, 0)
        self.assertEqual(decodes, paths)
        self.assertEqual(r["truth_reports"], [os.path.basename(p) for p in paths])
        self.assertEqual(r["benches"], {**{o: self.BENCH % o for o in S.OSCS}, "osc_hd": self.LATER})
        self.assertEqual([e["report"] for e in r["environment"]["truth"]], r["truth_reports"])
        for e in r["environment"]["truth"]:
            self.assertNotIn("netlist", e)

    def test_bench_path_is_the_one_of_the_decode_the_frequencies_came_from(self):
        """The later osc_hd report replaced on disk right after its decode: the published bench is the
        path decoded together with the frequencies, never the replacement's."""
        replaced = "sim/sensitivity/osc/replaced/tb_osc_hd.spice"

        def replace(p, rep):
            if rep["netlist"]["path"] == self.LATER:
                write_report(p, dict(rep, netlist={"path": replaced, "scope": "repo"}))

        with tempfile.TemporaryDirectory() as tmp:
            rc, r, decodes, paths = self._main(tmp, after_decode=replace)
            with gzip.open(paths[-1]) as f:
                self.assertEqual(json.load(f)["netlist"]["path"], replaced)
        self.assertEqual(rc, 0)
        self.assertEqual(decodes, paths)
        self.assertEqual(r["benches"]["osc_hd"], self.LATER)


if __name__ == "__main__":
    unittest.main()
