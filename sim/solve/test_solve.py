"""Deterministic negative controls for solve.py (synthetic data, no simulator).
Run: python3 -I sim/solve/test_solve.py"""
import math
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import make_envelope  # noqa: E402
import solve as S  # noqa: E402
A = S.A

COEF = {"osc_hd": (0.30, -0.05, 0.10, 0.10), "osc_nmos": (0.20, -0.20, 0.30, 0.02),
        "osc_pmos": (0.25, -0.02, 0.02, 0.30), "osc_wire": (0.10, 0.10, 0.03, 0.03),
        "osc_subth": (0.60, 0.50, 0.12, 0.15)}


def model(o, p, v, t):
    cv, ct, cn, cp = COEF[o]
    pn, pp = A.PCOORD[p]
    return 18.0 + cv * (v - 1.8) / 0.18 + ct * (t - 27) / 82.5 + cn * pn + cp * pp


def synth(drop=()):
    rows = [{"osc": o, "process": p, "vdd": v, "temp_c": t,
             "f_hz": None if (o, p, v, t) in drop else math.exp(model(o, p, v, t))}
            for o in A.OSCS for p in A.PROCESS for v in A.VDD for t in A.TEMP]
    return A.table(rows)


def mc(sig):
    return {o: sig for o in A.OSCS}


class Row2EvidenceTests(unittest.TestCase):
    def test_unidentified_cells_and_fallback_follow_the_grade(self):
        scenarios = [
            ({"1.80|27": {"identified": True}}, "PASS", 0, "all (V,T) cells identified"),
            ({"1.62|-40": {"identified": False}}, "FAIL", 1, "1.62 V / -40 C"),
            ({"1.98|125": {"identified": False}, "1.62|-40": {"gradable": False},
              "1.80|27": {"identified": True}}, "PASS", 2, "1.62 V / -40 C, 1.98 V / 125 C"),
        ]
        for cells, verdict, count, locations in scenarios:
            with self.subTest(cells=cells, fallback=verdict):
                grade = {"cells": cells, "total_cells": len(cells), "identified_cells": len(cells) - count}
                ratio = {"target_5_corner": grade, "fallback_slow_fast": {"verdict": verdict}}
                measurement = make_envelope.row2_measurement(ratio)
                self.assertEqual(measurement["worst_case"]["corner_id"], locations)
                self.assertEqual(measurement["worst_case"]["value"], count)
                self.assertEqual(measurement["status"], "fail" if count else "pass")
                self.assertIn("fallback (slow/fast) " + verdict, measurement["note"])

    def test_missing_unidentified_cell_cannot_turn_target_into_pass(self):
        grade = {"cells": {"1.80|27": {"identified": True}, "1.98|27": {"identified": False}},
                 "total_cells": 2, "identified_cells": 1, "verdict": "FAIL"}
        ratio = {"target_5_corner": grade, "fallback_slow_fast": {"verdict": "PASS"}}
        self.assertEqual(make_envelope.row2_measurement(ratio)["status"], "fail")
        del grade["cells"]["1.98|27"]
        with self.assertRaisesRegex(ValueError, "row 2 cell map disagrees with grade totals"):
            make_envelope.row2_measurement(ratio)

        # An equal-size map can still disagree with the declared identified count.
        grade["cells"]["1.98|27"] = {"identified": True}
        with self.assertRaisesRegex(ValueError, "row 2 cell map disagrees with grade totals"):
            make_envelope.row2_measurement(ratio)


class T(unittest.TestCase):
    def test_row1_complete_passes_missing_fails(self):
        self.assertEqual(S.row1(synth())["verdict_target"], "PASS")
        r = S.row1(synth(drop={("osc_wire", "ss", 1.62, -40)}))
        self.assertEqual(r["verdict_target"], "FAIL")
        self.assertEqual(len(r["target_bank_5"]["missing_cells"]), 1)
        self.assertEqual(r["verdict_fallback"], "PASS")  # wire is not in the fallback bank

    def test_row2_known_corner_recovered_and_perturbed_fails(self):
        good = S.row2(synth(), mc(1e-4), 200, 1)
        self.assertEqual(good["target_5_corner"]["verdict"], "PASS")
        bad = S.row2(synth(), mc(0.5), 200, 1)   # noise far above the corner spacing
        self.assertEqual(bad["target_5_corner"]["verdict"], "FAIL")

    def test_row3_recovers_known_voltage(self):
        r = S.row3(synth(), mc(1e-4), 100, 1)
        self.assertLess(r["worst_p99_abs_err_v"], 0.02)
        r = S.row3(synth(), mc(0.3), 100, 1)
        self.assertGreater(r["worst_p99_abs_err_v"], 0.05)

    def test_row4_recovers_known_temperature(self):
        r = S.row4(synth(), mc(1e-4), 100, 1)
        self.assertLess(r["worst_p99_abs_err_c"], 2.0)
        r = S.row4(synth(), mc(0.3), 100, 1)
        self.assertGreater(r["worst_p99_abs_err_c"], 10.0)

    def test_missing_cell_reduces_oscillator_set_not_imputed(self):
        r = S.row4(synth(drop={("osc_nmos", "tt", 1.8, -40)}), mc(1e-4), 50, 1)
        self.assertIn("osc_nmos", r["oscillators_excluded"])

    def test_grade_vs_bounds(self):
        self.assertEqual(S.grade_vs(0.015, "row3_V")["target"], "PASS")
        self.assertEqual(S.grade_vs(0.015, "row3_V")["stretch"], "FAIL")
        self.assertEqual(S.grade_vs(None, "row4_T")["target"], "NOT GRADED")


class TEST(unittest.TestCase):
    """The shared row 2/3/4 estimators themselves (synthetic data, no simulator)."""

    def test_solve_v_recovers_the_true_voltage_and_corner(self):
        tab = synth()
        oscs, t, p0, v0 = list(A.OSCS), 27, "sf", 1.80
        models = {(o, p): S.vmodel(tab, o, p, t, None, S.VGRID) for o in oscs for p in A.PROCESS}
        meas = {o: math.log(tab[(o, p0, v0, t)]) for o in oscs}
        _, v, p = S.solve_v(meas, models, {o: 1.0 for o in oscs}, oscs, S.VGRID)
        self.assertAlmostEqual(v, v0, places=6)
        self.assertEqual(p, p0)

    def test_solve_t_recovers_the_true_temperature(self):
        tab = synth()
        oscs, v0, t0 = list(A.OSCS), 1.80, -40
        mod = {o: [S.tmodel_delta(tab, o, v0, tt) for tt in S.TGRID] for o in oscs}
        d = {o: math.log(tab[(o, "tt", v0, t0)]) - math.log(tab[(o, "tt", 1.8, 27)]) for o in oscs}
        self.assertAlmostEqual(S.TGRID[S.solve_t(d, mod, {o: 1.0 for o in oscs}, oscs, S.TGRID)], t0, places=6)

    def test_classify_is_the_argmin_of_distances(self):
        cen = {"a": [0.0, 0.0], "b": [1.0, 0.0], "c": [0.0, 1.0]}
        x, w = [0.9, 0.1], [1.0, 1.0]
        d = S.distances(cen, x, w)
        self.assertEqual(sorted(d), ["a", "b", "c"])
        self.assertEqual(S.classify(cen, x, w), min(d, key=d.get))
        self.assertEqual(S.classify(cen, x, w), "b")


class TY(unittest.TestCase):
    """yield_samples.py: synthetic MC at the binding cells; no simulator."""

    @staticmethod
    def fake_mc(sig, seed=3):
        import random
        rng = random.Random(seed)
        tab = synth()
        smp = {}
        for (o, p, v, t), f in tab.items():
            smp["%s|%s|%.2f|%d" % (o, p, v, t)] = [f * math.exp(rng.gauss(0, sig)) for _ in range(20)]
        return tab, {"samples": smp}

    def test_low_noise_in_limits_and_defect_control_degrades(self):
        import yield_samples as Y
        tab, mc = self.fake_mc(1e-4)
        doc = Y.build(tab, mc, mc, 1, defect=0.5)
        by = {m["name"]: m for m in doc["measurements"]}
        self.assertEqual(len(by["row3_dV"]["samples"]), 20)
        self.assertTrue(all(abs(x) < 0.02 for x in by["row3_dV"]["samples"]))
        self.assertTrue(all(abs(x) < 5 for x in by["row4_dT"]["samples"]))
        self.assertTrue(all(x > 0 for x in by["row2_margin_tt"]["samples"]))
        # the seeded defect moves the row 3 estimate out of its limit
        self.assertTrue(any(abs(x) > 0.02 for x in by["row3_dV"]["negative_control"]["samples"]))

    def test_high_noise_fails_limits_and_missing_draw_is_null_not_imputed(self):
        import yield_samples as Y
        tab, mc = self.fake_mc(0.3)
        doc = Y.build(tab, mc, mc, 1)
        by = {m["name"]: m for m in doc["measurements"]}
        self.assertTrue(any(abs(x) > 0.02 for x in by["row3_dV"]["samples"]))
        mc["samples"]["osc_hd|tt|1.62|-40"][2] = None
        r3, _ = Y.row3_samples(tab, mc, 1)
        self.assertIsNone(r3[2])

    # ---- issue #288: cell eligibility is the analyzer's per-cell sigma, not a raw slot count.
    def _keep_two(self, mc, key):
        """Leave a cell its first two draws and null the rest: 20 slots, 2 usable (#288 repro)."""
        mc["samples"][key] = mc["samples"][key][:2] + [None] * 18

    def test_two_usable_draws_exclude_the_cell_not_the_row(self):
        # 20 slots with only 2 usable draws passed the raw slot-count check, then
        # crashed the weight arithmetic with a TypeError (squaring/dividing by a
        # missing sigma). Such a cell simply has no per-cell estimate, so the
        # oscillator drops out of that row's set and the row still builds.
        import yield_samples as Y
        tab, mc = self.fake_mc(1e-4)
        self._keep_two(mc, "osc_nmos|tt|1.62|-40")
        r3, o3 = Y.row3_samples(tab, mc, 1)
        self.assertIsNotNone(r3)
        self.assertNotIn("osc_nmos", o3)
        self._keep_two(mc, "osc_nmos|ff|1.62|27")
        r4, o4 = Y.row4_samples(tab, mc, mc, 1)
        self.assertIsNotNone(r4)
        self.assertNotIn("osc_nmos", o4)
        tab2, mc2 = self.fake_mc(1e-4)
        self._keep_two(mc2, "osc_nmos|ff|1.80|27")   # the row 4 calibration cell
        r4c, o4c = Y.row4_samples(tab2, mc2, mc2, 1)
        self.assertIsNotNone(r4c)
        self.assertNotIn("osc_nmos", o4c)
        for p in A.PROCESS:
            self._keep_two(mc, "osc_nmos|%s|1.98|27" % p)
        r2, o2 = Y.row2_samples(tab, mc, 1)
        self.assertIsNotNone(r2)
        self.assertNotIn("osc_nmos", o2)

    def test_build_survives_the_baseline_having_only_two_usable_draws(self):
        # The exact #288 report: osc_hd keeps 2 of 20 draws and rows 2, 3 and 4
        # all raised TypeError. The build must now complete: rows 3/4 drop
        # osc_hd, and row 2, whose baseline is gone, reports no measurement.
        import yield_samples as Y
        tab, mc = self.fake_mc(1e-4)
        for key in ("osc_hd|tt|1.98|27", "osc_hd|tt|1.62|-40", "osc_hd|ff|1.80|27"):
            self._keep_two(mc, key)
        doc = Y.build(tab, mc, mc, 1, defect=0.5)
        self.assertEqual([m["name"] for m in doc["measurements"]], ["row3_dV", "row4_dT"])
        for m in doc["measurements"]:
            with self.subTest(row=m["spec_row"]):
                self.assertEqual(len(m["samples"]), 20)
                self.assertNotIn(None, m["samples"])
                self.assertNotIn("negative_control", m)
        remaining = [o for o in A.OSCS if o != "osc_hd"]
        self.assertEqual(doc["cells"]["row3"]["oscillators"], remaining)
        self.assertEqual(doc["cells"]["row4"]["oscillators"], remaining)
        self.assertEqual(doc["cells"]["row2"]["oscillators"], [])

    def test_row2_controls_require_the_configured_defect_oscillator(self):
        from unittest.mock import patch
        import yield_samples as Y
        tab, mc = self.fake_mc(1e-4)
        self._keep_two(mc, "osc_nmos|tt|1.98|27")
        with patch.object(Y, "DEFECT_OSC", "osc_nmos"):
            doc = Y.build(tab, mc, mc, 1)
        margins = [m for m in doc["measurements"] if m["spec_row"] == "2"]
        self.assertEqual([m["name"] for m in margins], ["row2_margin_%s" % p for p in A.PROCESS])
        for m in margins:
            self.assertNotIn("negative_control", m)
        for m in doc["measurements"]:
            if m["spec_row"] in ("3", "4"):
                self.assertIn("osc_nmos", m["negative_control"]["description"])

    def test_one_eligible_oscillator_leaves_every_row_unused(self):
        import yield_samples as Y
        tab, mc = self.fake_mc(1e-4)
        for o in A.OSCS:
            if o != A.BASELINE:
                for cell in ("tt|1.98|27", "tt|1.62|-40", "ff|1.80|27"):
                    self._keep_two(mc, "%s|%s" % (o, cell))
        doc = Y.build(tab, mc, mc, 1)
        self.assertEqual(doc["measurements"], [])
        for row in ("row2", "row3", "row4"):
            with self.subTest(row=row):
                self.assertEqual(doc["cells"][row]["oscillators"], [])

    def test_zero_spread_cell_with_three_draws_is_eligible(self):
        # A zero mismatch sigma is a real estimate, not a missing one: the cell
        # stays weightable, and its 17 missing draws stay null at their indices.
        import yield_samples as Y
        tab, mc = self.fake_mc(1e-4)
        key = "osc_nmos|tt|1.62|-40"
        mc["samples"][key] = [mc["samples"][key][0]] * 3 + [None] * 17
        r3, o3 = Y.row3_samples(tab, mc, 1)
        self.assertIn("osc_nmos", o3)
        self.assertEqual(len(r3), 20)
        self.assertTrue(all(r3[k] is not None for k in range(3)))
        self.assertTrue(all(r3[k] is None for k in range(3, 20)))

    def test_missing_draw_in_eligible_cell_stays_null_rows_2_and_4(self):
        # Draw indices are preserved: a null draw among otherwise usable ones
        # yields a null sample at that index (measurement or calibration side),
        # never an imputed reading. Row 3 is covered above; rows 2 and 4 here.
        import yield_samples as Y
        tab, mc = self.fake_mc(1e-4)
        mc["samples"]["osc_nmos|ff|1.62|27"][2] = None      # row 4 measurement draw
        r4, _ = Y.row4_samples(tab, mc, mc, 1)
        self.assertIsNone(r4[2])
        mc["samples"]["osc_nmos|ff|1.80|27"][5] = None      # row 4 calibration draw
        r4, _ = Y.row4_samples(tab, mc, mc, 1)
        self.assertIsNone(r4[5])
        for p in A.PROCESS:
            mc["samples"]["osc_nmos|%s|1.98|27" % p][7] = None   # one row 2 draw
        r2, _ = Y.row2_samples(tab, mc, 1)
        for p in A.PROCESS:
            self.assertIsNone(r2[p][7])

    # ---- issue #136: the yield samples ARE the graded estimators, not a re-typed copy.
    # Both tests re-derive every sample by calling the shared estimator over the shared grid, so a
    # divergent search, residual or grid in either file breaks them. SIGMA is deliberately well above
    # the 1e-4 "clean" case: at 1e-4 every draw collapses onto one grid point and the comparison
    # passes for any grid at least as fine as solve.VGRID, which would make the guard vacuous. Each
    # test therefore also asserts the samples actually spread over several grid points.
    SIGMA = 0.02

    def test_row3_samples_use_the_graded_estimator_and_grid(self):
        import random
        import yield_samples as Y
        tab, mc = self.fake_mc(self.SIGMA)
        got, oscs = Y.row3_samples(tab, mc, 1)
        p0, v0, t0 = Y.CELLS["row3"]
        full = {(o, p): S.vmodel(tab, o, p, t0, None, S.VGRID) for o in oscs for p in A.PROCESS}
        ds, sg, _ = Y.draws(tab, mc, oscs, p0, v0, t0, random.Random("%s|y3|%s" % (1, 0.0)), 0.0)
        want = [None if rd is None else round(S.solve_v(rd, full, sg, oscs, S.VGRID)[1] - v0, 6) for rd in ds]
        self.assertGreater(len(set(got)), 3, "noise too low to distinguish grids; raise SIGMA")
        self.assertEqual(got, want)

    def test_row4_samples_use_the_graded_estimator_and_grid(self):
        import random
        import yield_samples as Y
        tab, mc = self.fake_mc(self.SIGMA)
        got, oscs = Y.row4_samples(tab, mc, mc, 1)
        p0, v0, t0 = Y.CELLS["row4"]
        mod = {o: [S.tmodel_delta(tab, o, v0, tt) for tt in S.TGRID] for o in oscs}
        ds, sg, _ = Y.draws(tab, mc, oscs, p0, v0, t0, random.Random("%s|y4|%s" % (1, 0.0)), 0.0)
        cs, scal, ncal = Y.draws(tab, mc, oscs, p0, 1.8, 27, random.Random("%s|y4cal|%s" % (1, 0.0)), 0.0)
        sd = {o: math.sqrt(sg[o] ** 2 + scal[o] ** 2) for o in oscs}
        want = []
        for k, rd in enumerate(ds):
            cal = cs[k % ncal] if ncal else None
            if rd is None or cal is None:
                want.append(None)
                continue
            d = {o: rd[o] - cal[o] for o in oscs}
            want.append(round(S.TGRID[S.solve_t(d, mod, sd, oscs, S.TGRID)] - t0, 4))
        self.assertGreater(len(set(got)), 3, "noise too low to distinguish grids; raise SIGMA")
        self.assertEqual(got, want)

    # ---- issue #317 (spec/decisions/0005): the row-4 seeded defect is injected on the measurement
    # draw only; the calibration read stays nominal (post-calibration drift). Before 0005 the same
    # defect was passed to both draws() calls, so it subtracted out exactly in d = rd - cal and the
    # control certified noise reshuffling, not estimator sensitivity. Every assertion below that goes
    # through row4_samples failed on that code: the list was the nominal all-zero one at every defect.
    # The calibrated() loop is the issue's measurement method (both RNG streams held fixed); it spells
    # the injection out itself, so it documents the sensitivity and row4_samples carries the regression.
    def test_row4_negative_control_moves_with_the_defect(self):
        import random
        import yield_samples as Y
        tab, mc = self.fake_mc(1e-4)
        p0, v0, t0 = Y.CELLS["row4"]
        oscs = list(A.OSCS)
        mod = {o: [S.tmodel_delta(tab, o, v0, tt) for tt in S.TGRID] for o in oscs}

        def calibrated(defect):
            # row4_samples' grading loop with both RNG streams held fixed (identically seeded per
            # arm, the issue's measurement method): the deltas differ only through the defect.
            ds, sg, _ = Y.draws(tab, mc, oscs, p0, v0, t0, random.Random("y4ctl"), defect)
            cs, scal, ncal = Y.draws(tab, mc, oscs, p0, 1.8, 27, random.Random("y4calctl"), 0.0)
            sd = {o: math.sqrt(sg[o] ** 2 + scal[o] ** 2) for o in oscs}
            out = []
            for k, rd in enumerate(ds):
                cal = cs[k % ncal] if ncal else None
                if rd is None or cal is None:
                    out.append(None)
                    continue
                d = {o: rd[o] - cal[o] for o in oscs}
                out.append(round(S.TGRID[S.solve_t(d, mod, sd, oscs, S.TGRID)] - t0, 4))
            return out

        nom, ctl, gross = calibrated(0.0), calibrated(Y.DEFECT), calibrated(0.5)
        self.assertNotEqual(nom, ctl)
        shift = [abs(c - n) for n, c in zip(nom, ctl)]
        self.assertTrue(all(x >= 0.5 for x in shift), shift)   # every draw moves >= one TGRID step
        self.assertTrue(all(abs(x) > 5 for x in gross))        # a gross defect fails the +-5 C limit
        fn_nom, _ = Y.row4_samples(tab, mc, mc, 1)             # and through row4_samples itself
        fn_ctl, _ = Y.row4_samples(tab, mc, mc, 1, Y.DEFECT)
        fn_gross, _ = Y.row4_samples(tab, mc, mc, 1, 0.5)
        self.assertNotEqual(fn_nom, fn_ctl)
        self.assertTrue(all(x is not None and abs(x) >= 0.5 for x in
                            (c - n for n, c in zip(fn_nom, fn_ctl))), (fn_nom, fn_ctl))
        self.assertTrue(all(x is not None and abs(x) > 5 for x in fn_gross), fn_gross)


    # ---- PR #406 review: bank draws are joined on the per-draw mismatch seed where asked to.
    def _seeded(self, drop_first_of=None):
        """fake_mc plus seeds. Oscillator `drop_first_of` (if any) lacks the two oldest draws of every
        cell, so pooled positions disagree across oscillators exactly as in a pooled campaign."""
        tab, mc = self.fake_mc(1e-4)
        mc["mismatch_seeds"] = {}
        for key, vals in mc["samples"].items():
            seeds = list(range(100, 120))
            if key.startswith(drop_first_of or "\0"):
                seeds, vals = seeds[2:], vals[2:]
                mc["samples"][key] = vals
            mc["mismatch_seeds"][key] = seeds
        return tab, mc

    def test_pair_by_seed_joins_on_the_draw_not_the_position(self):
        import yield_samples as Y
        tab, mc = self._seeded("osc_subth|")
        key = "%s|%s|%.2f|%d"
        # Positional: oscillators have 20 draws except osc_subth with 18, so position k is a different
        # draw in osc_subth than in the others. Joined: 18 trials, each one seed in every oscillator.
        j = Y._join_on_seed(mc, list(Y.A.OSCS), "tt", 1.98, 27)
        self.assertEqual({len(v) for v in j.values()}, {18})
        for o in Y.A.OSCS:
            full = dict(zip(mc["mismatch_seeds"][key % (o, "tt", 1.98, 27)], mc["samples"][key % (o, "tt", 1.98, 27)]))
            self.assertEqual(j[o], [full[x] for x in range(102, 120)], o)

    def test_pair_by_seed_keeps_an_errored_draw_as_null_and_refuses_bad_seeds(self):
        import yield_samples as Y
        tab, mc = self._seeded("osc_subth|")
        mc["samples"]["osc_hd|tt|1.98|27"][5] = None          # seed 105 errored in osc_hd only
        old = Y.PAIR_CELLS
        Y.PAIR_CELLS = frozenset([("tt", 1.98, 27)])
        try:
            r2, _ = Y.row2_samples(tab, mc, 1)
            self.assertEqual(len(r2["tt"]), 18)
            self.assertEqual([k for k, x in enumerate(r2["tt"]) if x is None], [3])   # 105 is trial 3
            mc["mismatch_seeds"]["osc_hd|tt|1.98|27"][4] = mc["mismatch_seeds"]["osc_hd|tt|1.98|27"][3]
            with self.assertRaises(SystemExit):
                Y.row2_samples(tab, mc, 1)
            del mc["mismatch_seeds"]
            with self.assertRaises(SystemExit):
                Y.row2_samples(tab, mc, 1)
        finally:
            Y.PAIR_CELLS = old

    def test_unpaired_cells_keep_the_positional_convention(self):
        import yield_samples as Y
        tab, mc = self._seeded("osc_subth|")
        r2, _ = Y.row2_samples(tab, mc, 1)
        self.assertEqual(len(r2["tt"]), 18)                   # min over oscillators, as before

    def test_provenance_names_the_input_engine_versions(self):
        import yield_samples as Y
        tab, mc = self.fake_mc(1e-4)
        mc["environment"] = [{"engine_version": "46"}, {"engine_version": "46"}]
        self.assertTrue(Y.build(tab, mc, mc, 1)["provenance"]["rng"].startswith("ngspice-46 mismatch MC"))
        mc["environment"].append({"engine_version": "47"})
        self.assertTrue(Y.build(tab, mc, mc, 1)["provenance"]["rng"].startswith("ngspice-46 and ngspice-47 mismatch MC"))

    # ---- issue #440: a --pair-by-seed selector that names no graded cell is refused -- never paired
    # by position under a provenance that claims a seed join. None of the refusals below was raised on
    # that code: ("tt", 1.981, 27) fell back to the positional draw and the document still said
    # "tt 1.98 V / 27 C".
    def _build_paired(self, tab, mc, cells):
        """build() under PAIR_CELLS = cells (restored on exit) -> (document, cells _join_on_seed ran on)."""
        from unittest.mock import patch
        import yield_samples as Y
        with patch.object(Y, "PAIR_CELLS", frozenset(cells)), \
                patch.object(Y, "_join_on_seed", wraps=Y._join_on_seed) as spy:
            doc = Y.build(tab, mc, mc, 1)
        return doc, {c.args[2:] for c in spy.call_args_list}

    def _refused(self, tab, mc, cells):
        """The message of the SystemExit build() raises under PAIR_CELLS = cells (restored on exit)."""
        from unittest.mock import patch
        import yield_samples as Y
        with patch.object(Y, "PAIR_CELLS", frozenset(cells)):
            with self.assertRaises(SystemExit) as cm:
                Y.build(tab, mc, mc, 1)
        return str(cm.exception)

    def test_build_joins_exactly_the_named_cells_and_the_provenance_lists_those_alone(self):
        import yield_samples as Y
        tab, mc = self._seeded("osc_subth|")
        asked = {("ss", 1.98, 27), ("tt", 1.62, -40), ("ff", 1.62, 27)}
        doc, joined = self._build_paired(tab, mc, asked)
        self.assertEqual(joined, asked)   # every named cell and nothing else: not the unnamed row-2
        #                                # corners, not the row-4 calibration read at 1.80 V / 27 C
        self.assertEqual(doc["provenance"]["pairing"],
                         "per-draw join on environment mismatch_seed at: ff 1.62 V / 27 C, "
                         "ss 1.98 V / 27 C, tt 1.62 V / -40 C")
        by = {m["name"]: m["samples"] for m in doc["measurements"]}
        pos, _ = self._build_paired(tab, mc, set())
        un = {m["name"]: m["samples"] for m in pos["measurements"]}
        self.assertNotIn("pairing", pos["provenance"])
        self.assertNotEqual(by["row2_margin_ss"], un["row2_margin_ss"])   # the named corner is a seed join
        for p in A.PROCESS:
            if p != "ss":
                self.assertEqual(by["row2_margin_%s" % p], un["row2_margin_%s" % p])   # unnamed: positional
        every = {("ff", 1.62, 27), ("tt", 1.62, -40)} | {(p, 1.98, 27) for p in A.PROCESS}
        self.assertEqual({c for cs in Y.pair_cells().values() for c in cs}, every)
        _, joined = self._build_paired(tab, mc, every)
        self.assertEqual(joined, every)   # pair_cells() names exactly the cells the rows can join

    def test_unsupported_pair_cell_is_refused_by_name_never_paired_by_position(self):
        tab, mc = self._seeded("osc_subth|")
        for cells, typo in (([("tt", 1.981, 27)], "tt:1.981:27"),                    # the issue's typo
                            ([("tt", 1.98, 27), ("sf", 1.981, 27)], "sf:1.981:27"),  # mixed with a valid one
                            ([("ff", 1.8, 27)], "ff:1.8:27")):                       # the calibration read
            with self.subTest(cells=cells):
                msg = self._refused(tab, mc, cells)
                self.assertIn(typo, msg)                   # the selector as typed, its voltage unrounded

    def test_pair_cell_of_a_row_that_graded_nothing_is_refused(self):
        tab, mc = self._seeded("osc_subth|")
        for o in A.OSCS:
            if o != A.BASELINE:
                self._keep_two(mc, "%s|ff|1.62|27" % o)   # row 4 keeps a single eligible oscillator
        msg = self._refused(tab, mc, [("ff", 1.62, 27), ("tt", 1.98, 27)])
        self.assertIn("ff:1.62:27", msg)
        self.assertIn("too few eligible oscillators", msg)
        self.assertNotIn("tt:1.98:27", msg)               # only the cell whose row is missing is named
        doc, joined = self._build_paired(tab, mc, {("tt", 1.98, 27)})   # a graded row still pairs
        self.assertEqual(joined, {("tt", 1.98, 27)})
        self.assertEqual(doc["provenance"]["pairing"],
                         "per-draw join on environment mismatch_seed at: tt 1.98 V / 27 C")
        self.assertNotIn("row4_dT", [m["name"] for m in doc["measurements"]])

    def test_cli_refuses_an_unmatched_pair_cell_and_publishes_no_samples_file(self):
        import json
        import subprocess
        import tempfile
        tab, mc = self._seeded("osc_subth|")
        key = "osc_hd|tt|1.98|27"
        mc["mismatch_seeds"][key] = [s + 1000 for s in mc["mismatch_seeds"][key]]
        rows = [{"osc": o, "process": p, "vdd": v, "temp_c": t, "f_hz": f} for (o, p, v, t), f in tab.items()]
        with tempfile.TemporaryDirectory(prefix="yield-pair-") as tmp:
            freq, mcf, out = [os.path.join(tmp, n) for n in ("freq.json", "mc.json", "samples.json")]
            with open(freq, "w") as f:
                json.dump({"rows": rows}, f)

            def build(selector):
                with open(mcf, "w") as f:
                    json.dump(mc, f)
                return subprocess.run([sys.executable, "-I", os.path.join(HERE, "yield_samples.py"), "build",
                                       freq, mcf, mcf, "--pair-by-seed", selector, "-o", out],
                                      stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True)

            p = build("ss:1.98:27,tt:1.981:27")
            self.assertNotEqual(p.returncode, 0, p.stdout)
            self.assertIn("tt:1.981:27", p.stdout)
            self.assertFalse(os.path.exists(out))
            p = build("ss:1.98:27,tt:1.98:27")
            self.assertNotEqual(p.returncode, 0, p.stdout)
            self.assertIn("tt:1.98:27", p.stdout)
            self.assertIn("no shared mismatch seeds", p.stdout)
            self.assertNotIn("ss:1.98:27", p.stdout)
            self.assertFalse(os.path.exists(out))

            # One shared seed gives tt a trial even when its reading errored.
            mc["mismatch_seeds"][key][0] = 105
            mc["samples"][key][0] = None
            p = build("ss:1.98:27,tt:1.98:27")
            self.assertEqual(p.returncode, 0, p.stdout)
            with open(out) as f:
                doc = json.load(f)
            samples = {m["name"]: m["samples"] for m in doc["measurements"]}
            self.assertEqual(samples["row2_margin_tt"], [None])
            self.assertEqual(len(samples["row2_margin_ss"]), 18)
            self.assertEqual(doc["provenance"]["pairing"],
                             "per-draw join on environment mismatch_seed at: ss 1.98 V / 27 C, tt 1.98 V / 27 C")


if __name__ == "__main__":
    unittest.main()
