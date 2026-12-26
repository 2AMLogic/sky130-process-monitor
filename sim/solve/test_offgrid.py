#!/usr/bin/env python3
"""Hermetic tests for the off-grid comparison (issue #462): synthetic surfaces only, no report, no
simulator, no PDK. Run: python3 -I sim/solve/test_offgrid.py"""
import math
import os
import sys
import unittest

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


def synth(surface, dead=()):
    def f(k, p, v, t):
        return math.exp(18.0 + surface(k, v, t) + PSHIFT[p] * (1 + 0.3 * k))

    tab = {(o, p, v, t): f(k, p, v, t)
           for k, o in enumerate(S.OSCS) for p in S.PROC for v in S.VDD for t in S.TEMP}
    rows = [{"osc": o, "process": "tt", "vdd": v, "temp_c": t, "n_edges": 2 if (o, v, t) in dead else 400,
             "f_hz": None if (o, v, t) in dead else f(k, "tt", v, t)}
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


if __name__ == "__main__":
    unittest.main()
