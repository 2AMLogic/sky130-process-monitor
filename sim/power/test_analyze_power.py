"""Unit tests with synthetic and archived reports (no simulator). Run: python3 -I sim/power/test_analyze_power.py

The subject is the ONE thing the power grader decides on its own data: which active cells are gradable.
That must be the #8 rule and nothing else — a cell the #8 frequency surface records as MISSING must not
have its mean supply current folded into the row-7 "worst oscillator, worst cell" binding figure.
"""
import filecmp
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import analyze_power as P  # noqa: E402

_SENS = P._SENS


def _load_by_path(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def crossings(n, period_s=1e-9):
    """n rising-crossing times, evenly spaced (a ring that ran exactly n edges into the window)."""
    return [(k + 1) * period_s for k in range(n)]


def report(cells, kind="active", osc="osc_hd", i_a=1.5e-4, status="pass"):
    """A synthetic `klt sim` report. cells = {(process, vdd, temp_c): n_crossings or None}."""
    corners = []
    for (p, v, t), n in sorted(cells.items(), key=lambda kv: str(kv[0])):
        meas = []
        if kind == "active":
            meas.append({"name": "i_avg", "value": i_a, "unit": "A"})
            if n is not None:
                meas.append({"name": "t_rise", "value": n, "unit": "s", "crossings": {"times": crossings(n)}})
        else:
            meas.append({"name": "i_vdd", "value": i_a, "unit": "A"})
        corners.append({"process": p, "supply_v": {"vdd": v}, "temperature_c": t,
                        "status": status, "measurements": meas})
    return {"netlist": {"path": "sim/power/tb/%s_%s.spice" % (kind, osc), "scope": "repo"},
            "corners": corners, "environment": {}}


def extract_one(module=None, **kw):
    """Run extract() over one synthetic report; returns {(osc, process, vdd, temp_c): i_a}."""
    rep = report(**kw)
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "r.json")
        with open(path, "w") as f:
            json.dump(rep, f)
        tab = (module or P).extract([path])
    return {(r["osc"], r["process"], r["vdd"], r["temp_c"]): r["i_a"] for r in tab["rows"]}


class GradabilityBoundary(unittest.TestCase):
    def test_eight_crossings_is_missing_nine_is_graded(self):
        # The off-by-one this file exists to pin down: 8 crossings is 4 full cycles after the 3 dropped
        # start-up edges, which #8 reports as MISSING. It must not be graded for power.
        got = extract_one(cells={("tt", 1.80, 27): 8, ("ff", 1.80, 27): 9})
        self.assertIsNone(got[("osc_hd", "tt", 1.8, 27)])
        self.assertEqual(got[("osc_hd", "ff", 1.8, 27)], 1.5e-4)

    def test_boundary_matches_freq_from_crossings_exactly(self):
        # The invariant, not the number: gradable here iff #8 yields a frequency there.
        cells = {("tt", 1.80, t): n for t, n in zip(range(0, 15), range(0, 15))}
        got = extract_one(cells=cells)
        for t, n in zip(range(0, 15), range(0, 15)):
            sens_has_f = _SENS.freq_from_crossings(crossings(n)) is not None
            power_graded = got[("osc_hd", "tt", 1.8, t)] is not None
            self.assertEqual(power_graded, sens_has_f,
                             "n=%d: power graded=%s but #8 frequency=%s" % (n, power_graded, sens_has_f))

    def test_min_edges_is_derived_not_restated(self):
        self.assertEqual(P.MIN_EDGES, _SENS.SKIP_EDGES + _SENS.MIN_CYCLES + 1)
        self.assertIs(P._SENS.SKIP_EDGES, _SENS.SKIP_EDGES)

    def test_min_edges_follows_a_change_to_the_sensitivity_constants(self):
        """The grader must TRACK sim/sensitivity/analyze.py, not agree with it by coincidence.

        Load an unmodified copy of analyze_power.py beside a sensitivity module whose SKIP_EDGES and
        MIN_CYCLES are 4 and 7, and the boundary must move to 12. A grader holding its own literal would
        keep admitting cells at 8 (or at 9) and fail here — which is what this repo had before issue #173.
        """
        real_sens = os.path.abspath(os.path.join(HERE, "..", "sensitivity", "analyze.py"))
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, "sensitivity"))
            os.makedirs(os.path.join(d, "power"))
            with open(os.path.join(d, "sensitivity", "analyze.py"), "w") as f:
                f.write("import importlib.util\n"
                        "_s = importlib.util.spec_from_file_location('real_sens', %r)\n"
                        "_m = importlib.util.module_from_spec(_s)\n"
                        "_s.loader.exec_module(_m)\n"
                        "OSCS, _load, _remote = _m.OSCS, _m._load, _m._remote\n"
                        "SKIP_EDGES, MIN_CYCLES = 4, 7\n" % real_sens)
            shutil.copyfile(os.path.join(HERE, "analyze_power.py"),
                            os.path.join(d, "power", "analyze_power.py"))
            moved = _load_by_path("analyze_power_moved", os.path.join(d, "power", "analyze_power.py"))
        self.assertEqual(moved.MIN_EDGES, 12)
        got = extract_one(cells={("tt", 1.80, 27): 11, ("ff", 1.80, 27): 12}, module=moved)
        self.assertIsNone(got[("osc_hd", "tt", 1.8, 27)])
        self.assertEqual(got[("osc_hd", "ff", 1.8, 27)], 1.5e-4)

    def test_pex_grader_uses_the_same_threshold(self):
        pex = _load_by_path("grade_pex", os.path.join(HERE, "..", "pex", "grade_pex.py"))
        self.assertEqual(pex.MIN_EDGES, P.MIN_EDGES)
        self.assertEqual(pex.MIN_EDGES, 9)  # the committed value; the records are graded at 9


class NeverGradedWithoutData(unittest.TestCase):
    def test_enough_crossings_but_no_mean_current(self):
        got = extract_one(cells={("tt", 1.80, 27): 20}, i_a=None)
        self.assertIsNone(got[("osc_hd", "tt", 1.8, 27)])

    def test_failed_unit_is_never_graded(self):
        got = extract_one(cells={("tt", 1.80, 27): 20}, status="fail")
        self.assertIsNone(got[("osc_hd", "tt", 1.8, 27)])

    def test_no_t_rise_measurement_at_all(self):
        got = extract_one(cells={("tt", 1.80, 27): None})
        self.assertIsNone(got[("osc_hd", "tt", 1.8, 27)])

    def test_idle_does_not_apply_the_oscillation_rule(self):
        # Idle is an `op` analysis with the ring gated off: there are no crossings and none are required.
        got = extract_one(cells={("tt", 1.80, 27): None}, kind="idle", i_a=-3e-7)
        self.assertEqual(got[("osc_hd", "tt", 1.8, 27)], 3e-7)


class GradeDoesNotMoveTheRecordedVerdict(unittest.TestCase):
    def test_committed_row7_grade_reproduces_from_the_committed_table(self):
        # grade() reads i_a only, so the threshold correction cannot re-grade the 2026-11-05 record.
        rec = os.path.join(HERE, "records", "2026-11-05-power-table-complete.json")
        want = os.path.join(HERE, "records", "2026-11-05-power-grade-complete.json")
        with open(rec) as f:
            got = P.grade(json.load(f))
        with open(want) as f:
            self.assertEqual(json.loads(json.dumps(got, sort_keys=True)), json.load(f))


class Issue279IdleRebench(unittest.TestCase):
    """extract() must tolerate the candidate / cross-check reports (issue #279) sitting in the same
    -o tree, and must be able to carry a prior table's active rows verbatim when only the idle half
    is re-run."""

    def test_unknown_bench_report_yields_no_rows(self):
        rep = report(cells={("tt", 1.80, 27): 20})  # a graded active cell, to prove rows still flow
        rep["netlist"]["path"] = "sim/power/tb/gated_subth_idle.spice"
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "r.json")
            with open(path, "w") as f:
                json.dump(rep, f)
            tab = P.extract([path])
        self.assertEqual(tab["rows"], [])
        self.assertEqual(len(tab["environment"]), 1)
        self.assertIsNone(tab["environment"][0]["oscillator"])

    def test_generated_bench_paths_are_classified_explicitly(self):
        # Every committed request's deck: graded benches map to (kind, osc); all others to (None, None).
        graded = {"active_osc_hd": ("active", "osc_hd"), "idle_osc_wire": ("idle", "osc_wire"),
                  "idle_osc_nmos_settle": ("idle", "osc_nmos"), "idle_osc_wire_settle": ("idle", "osc_wire")}
        for stem, want in graded.items():
            self.assertEqual(P.classify_bench("sim/power/tb/%s.spice" % stem), want)
        for stem in ("xcheck_settle_osc_nmos_ic", "xcheck_settle_osc_nmos_norshunt",
                     "xcheck_settle_osc_wire_ic", "xcheck_settle_osc_wire_norshunt",
                     "gated_subth_idle", "gated_subth_idle_tran", "gated_subth_active"):
            self.assertEqual(P.classify_bench("sim/power/tb/%s.spice" % stem), (None, None), stem)

    def test_idle_crosscheck_report_never_displaces_a_genuine_active_row(self):
        # Mixed -o tree: a genuine active cell, then an xcheck idle-current report for the same cell.
        good = report(cells={("tt", 1.80, 27): 20}, osc="osc_wire")
        xc = report(cells={("tt", 1.80, 27): None}, kind="idle", osc="osc_wire", i_a=None)
        xc["netlist"]["path"] = "sim/power/tb/xcheck_settle_osc_wire_ic.spice"
        with tempfile.TemporaryDirectory() as d:
            paths = []
            for n, rep in enumerate((good, xc)):
                paths.append(os.path.join(d, "r%d.json" % n))
                with open(paths[-1], "w") as f:
                    json.dump(rep, f)
            tab = P.extract(paths)
        self.assertEqual([(r["kind"], r["osc"], r["i_a"]) for r in tab["rows"]], [("active", "osc_wire", 1.5e-4)])
        grade_get = {(r["kind"], r["osc"], r["process"], r["vdd"], r["temp_c"]): r["i_a"] for r in tab["rows"]}
        self.assertEqual(grade_get[("active", "osc_wire", "tt", 1.8, 27)], 1.5e-4)

    def test_archived_diagnostics_on_graded_decks_cannot_override_table(self):
        records = os.path.join(HERE, "records")
        with open(os.path.join(records, "2026-11-21-power-table.json")) as f:
            table_rows = json.load(f)["rows"]
        for name, kind, osc in (("probe_op_osc_nmos_sf162_a", "idle", "osc_nmos"),
                                ("probe_op_osc_nmos_sf162_b", "idle", "osc_nmos"),
                                ("active_osc_subth_cells", "active", "osc_subth")):
            diagnostic = P.extract([os.path.join(records, "reports", name + ".json.gz")])["rows"]
            for first, rows in (("table", table_rows + diagnostic), ("diagnostic", diagnostic + table_rows)):
                with self.subTest(report=name, first=first):
                    with self.assertRaisesRegex(ValueError, f"duplicate power cell: {kind} {osc}"):
                        P.grade({"rows": rows})

    def test_carry_active_appends_prior_active_rows_verbatim(self):
        rep = report(cells={("tt", 1.80, 27): 20})
        prior = {"kind": "SIMULATED",
                 "rows": [{"kind": "active", "osc": "osc_hd", "process": "ff", "vdd": 1.98,
                           "temp_c": -40, "i_a": 8.8e-4, "unit_status": "pass"}],
                 "environment": []}
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "r.json")
            with open(path, "w") as f:
                json.dump(rep, f)
            prior_path = os.path.join(d, "prior.json")
            with open(prior_path, "w") as f:
                json.dump(prior, f)
            tab = P.extract([path], carry_active=prior_path)
        self.assertEqual([r for r in tab["rows"] if r["kind"] == "active" and r["process"] == "ff"],
                         prior["rows"])
        self.assertTrue(any(r["kind"] == "active" and r["process"] == "tt" for r in tab["rows"]))


class Issue295CandidateAnalysis(unittest.TestCase):
    """cand_idle / cand_ab: the comparison is derived from per-cell data; frequency comes from edge
    timestamps under the nine-edge rule, never from capped counts."""

    def _write(self, d, name, rep):
        path = os.path.join(d, name)
        with open(path, "w") as f:
            json.dump(rep, f)
        return path

    def test_cand_idle_derives_reduction_per_cell(self):
        rep = report(cells={("tt", 1.80, 27): None}, kind="idle", osc="osc_subth", i_a=-4.78e-10)
        un = {"rows": [{"kind": "idle", "osc": "osc_subth", "process": "tt", "vdd": 1.8, "temp_c": 27, "i_a": 1.0044e-6}]}
        with tempfile.TemporaryDirectory() as d:
            r = P.cand_idle(self._write(d, "r.json", rep), un)
        c = r["cells"]["tt|1.80|27"]
        self.assertAlmostEqual(c["reduction_x"], 1.0044e-6 / 4.78e-10)
        self.assertEqual(r["cells_present"], 1)

    def test_cand_ab_uses_timestamps_and_reports_missing_pairs(self):
        def rep(times_by_cell, vbp):
            corners = []
            for (p, v, t), times in times_by_cell.items():
                meas = [{"name": "t_rise", "unit": "s", "crossings": {"times": times}},
                        {"name": "vbp_avg", "value": vbp, "unit": "V"}]
                for tt, val in (("2n", vbp * 0.5), ("5n", vbp * 0.995), ("10n", vbp)):
                    meas.append({"name": "vbp_" + tt, "value": val, "unit": "V"})
                corners.append({"process": p, "supply_v": {"vdd": v}, "temperature_c": t, "status": "pass",
                                "measurements": meas})
            return {"netlist": {"path": "x.spice"}, "corners": corners, "environment": {}}
        a = rep({("tt", 1.8, 27): crossings(20, 1e-6), ("sf", 1.8, -40): crossings(5, 1e-6)}, 1.5)
        g = rep({("tt", 1.8, 27): crossings(20, 1.02e-6), ("sf", 1.8, -40): crossings(5, 1e-6)}, 1.5)
        with tempfile.TemporaryDirectory() as d:
            r = P.cand_ab(self._write(d, "a.json", a), self._write(d, "g.json", g))["cells"]
        nom = r["tt|1.80|27"]
        self.assertAlmostEqual(nom["f_ratio_gated_over_ungated"], 1 / 1.02, places=6)
        self.assertEqual(nom["gated"]["vbp_settled_by"], "5n")  # 0.995 is within 1%, 0.5 is not
        self.assertTrue(r["sf|1.80|-40"]["pair"].startswith("MISSING"))
        self.assertIsNone(r["sf|1.80|-40"]["f_ratio_gated_over_ungated"])


# The CLI layer is exercised end-to-end, exactly as documented (`python3 -I
# sim/power/analyze_power.py ...` from the repo root), because the bug these tests regress lived in the
# option parsing itself: the hand-written dispatcher took `paths = a[2:i]` up to the first `-o`, so a
# report named after `-o OUT` was silently dropped while the command exited 0 -- and next to
# `--carry-active` the 225 carried rows made the truncated extraction look complete (issue #408).

REPO = os.path.dirname(os.path.dirname(HERE))


def _run_cli(*args):
    """Run analyze_power.py the documented way (python3 -I, repo root); return (exit status, output)."""
    p = subprocess.run([sys.executable, "-I", os.path.join(HERE, "analyze_power.py")] + list(args),
                       cwd=REPO, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True)
    return p.returncode, p.stdout


def _prior_table(path, process="ff"):
    """A prior power table carrying ONE active row at `process`, to be carried by --carry-active."""
    with open(path, "w") as f:
        json.dump({"kind": "SIMULATED",
                   "rows": [{"kind": "active", "osc": "osc_hd", "process": process, "vdd": 1.98,
                             "temp_c": -40, "i_a": 8.8e-4, "unit_status": "pass"}],
                   "environment": []}, f)
    return path


class CommandLineTests(unittest.TestCase):
    """Regression tests for the command-line layer (issue #408)."""

    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.TemporaryDirectory(prefix="analyze-power-cli-")

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    def _out(self, name):
        return os.path.join(self._tmp.name, name)

    def _reports(self, specs):
        """Synthetic active reports, one oscillator and process each; specs = [(osc, process), ...]."""
        paths = []
        for n, (osc, proc) in enumerate(specs):
            path = self._out("r%d.json" % n)
            with open(path, "w") as f:
                json.dump(report(cells={(proc, 1.80, 27): 20}, osc=osc), f)
            paths.append(path)
        return paths

    def _table(self, path):
        with open(path) as f:
            return json.load(f)

    def _assert_usage_error(self, argv, out_path):
        """A usage error: non-zero exit, `usage:` on the output, no traceback, nothing written."""
        rc, out = _run_cli(*argv)
        self.assertNotEqual(rc, 0, "%r exited 0" % (argv,))
        self.assertIn("usage:", out)
        self.assertNotIn("Traceback", out)
        self.assertFalse(os.path.exists(out_path), "%r wrote a file despite failing" % (argv,))

    def test_report_after_the_output_option_contributes(self):
        a, b = self._reports([("osc_hd", "tt"), ("osc_wire", "ss")])
        rc, out = _run_cli("extract", a, "-o", self._out("after.json"), b)
        self.assertEqual(rc, 0, out)
        rc, out = _run_cli("extract", a, b, "-o", self._out("before.json"))
        self.assertEqual(rc, 0, out)
        self.assertTrue(filecmp.cmp(self._out("after.json"), self._out("before.json"), shallow=False),
                        "the output must not depend on where -o sits among the reports")
        after = self._table(self._out("after.json"))
        self.assertEqual([e["report"] for e in after["environment"]], [a, b],
                         "every supplied report must contribute, in the order supplied")
        self.assertEqual([(r["osc"], r["process"]) for r in after["rows"]],
                         [("osc_hd", "tt"), ("osc_wire", "ss")])

    def test_carry_active_on_either_side_of_the_reports(self):
        a, b = self._reports([("osc_hd", "tt"), ("osc_wire", "ss")])
        prior = _prior_table(self._out("prior.json"))
        for name, argv in (("carry_first.json", ("extract", "--carry-active", prior, a, b, "-o", self._out("carry_first.json"))),
                           ("carry_last.json", ("extract", a, b, "--carry-active", prior, "-o", self._out("carry_last.json"))),
                           ("carry_mid.json", ("extract", a, "--carry-active", prior, "-o", self._out("carry_mid.json"), b))):
            with self.subTest(argv=argv):
                rc, out = _run_cli(*argv)
                self.assertEqual(rc, 0, out)
                self.assertTrue(filecmp.cmp(self._out("carry_first.json"), self._out(name), shallow=False),
                                "%s differs: the --carry-active position or a report after -o changed the table" % name)
        tab = self._table(self._out("carry_first.json"))
        self.assertEqual([e["report"] for e in tab["environment"]], [a, b],
                         "the reports named after -o never reached extract()")
        self.assertEqual([(r["kind"], r["osc"], r["process"]) for r in tab["rows"]],
                         [("active", "osc_hd", "tt"), ("active", "osc_wire", "ss"), ("active", "osc_hd", "ff")],
                         "both reports' cells, then the prior table's active rows carried verbatim")

    def test_extract_requires_at_least_one_report(self):
        # The old dispatcher exited 0 with a table of carried rows only (no report at all).
        prior = _prior_table(self._out("prior.json"))
        self._assert_usage_error(("extract", "--carry-active", prior, "-o", self._out("empty.json")),
                                 self._out("empty.json"))
        self._assert_usage_error(("extract", "-o", self._out("bare.json")), self._out("bare.json"))

    def test_unknown_flag_is_a_usage_error(self):
        # `grade TABLE --jsonn OUT` used to exit 0, print the verdict and write nothing.
        table = os.path.join(HERE, "records", "2026-11-21-power-table.json")
        self._assert_usage_error(("grade", table, "--jsonn", self._out("typo.json")), self._out("typo.json"))
        a, _ = self._reports([("osc_hd", "tt"), ("osc_wire", "ss")])
        # allow_abbrev=False: a prefix of --carry-active is not accepted either
        self._assert_usage_error(("extract", a, "--carry", self._out("x.json"), "-o", self._out("abbrev.json")),
                                 self._out("abbrev.json"))

    def test_a_missing_option_value_is_a_usage_error(self):
        # `extract REPORT -o` used to die with an IndexError traceback.
        a, _ = self._reports([("osc_hd", "tt"), ("osc_wire", "ss")])
        self._assert_usage_error(("extract", a, "-o"), self._out("none.json"))
        self._assert_usage_error(("extract", a, "--carry-active"), self._out("none.json"))
        table = os.path.join(HERE, "records", "2026-11-21-power-table.json")
        self._assert_usage_error(("grade", table, "--json"), self._out("none.json"))

    def test_help_prints_usage_and_exits_zero(self):
        # `--help` used to exit 1 with the docstring as the error text.
        for argv in (("--help",), ("-h",), ("extract", "--help"), ("grade", "-h"),
                     ("cand-idle", "--help"), ("cand-ab", "--help")):
            with self.subTest(argv=argv):
                rc, out = _run_cli(*argv)
                self.assertEqual(rc, 0, out)
                self.assertIn("analyze_power.py", out)
                self.assertNotIn("Traceback", out)
        rc, out = _run_cli("extract", "--help")
        self.assertIn("usage: analyze_power.py extract", out)
        self.assertIn("--carry-active PRIOR_TABLE.json", out)
        rc, out = _run_cli("cand-idle", "--help")
        self.assertIn("usage: analyze_power.py cand-idle", out)
        self.assertIn("CAND_IDLE_REPORT.json", out)
        self.assertIn("UNGATED_POWER_TABLE.json", out)

    def test_an_unknown_command_exits_nonzero(self):
        for argv in ((), ("grades", self._out("x.json")), ("extract--", self._out("x.json"))):
            with self.subTest(argv=argv):
                rc, out = _run_cli(*argv)
                self.assertNotEqual(rc, 0)
                self.assertNotIn("Traceback", out)

    def test_documented_invocations_reproduce_the_committed_records(self):
        # records/2026-11-21-idle-settle.md:214-216 on the committed gz reports. Each record ends in `}`
        # with no trailing newline (json.dump, indent=1, sort_keys=True), so this pins the exact bytes.
        rec = os.path.join(HERE, "records")
        rep = os.path.join(rec, "reports")
        for argv, name in ((("cand-idle", os.path.join(rep, "gated_subth_idle.json.gz"),
                            os.path.join(rec, "2026-11-21-power-table.json"), "-o", self._out("ci.json")),
                            "2026-11-23-cand-idle.json"),
                           (("cand-ab", os.path.join(rep, "active_osc_subth_cells.json.gz"),
                             os.path.join(rep, "gated_subth_active_cells.json.gz"), "-o", self._out("ca.json")),
                            "2026-11-23-cand-ab.json"),
                           (("grade", os.path.join(rec, "2026-11-21-power-table.json"),
                             "--json", self._out("g21.json")), "2026-11-21-power-grade.json"),
                           (("grade", os.path.join(rec, "2026-11-05-power-table-complete.json"),
                             "--json", self._out("g05.json")), "2026-11-05-power-grade-complete.json")):
            with self.subTest(record=name):
                rc, out = _run_cli(*argv)
                self.assertEqual(rc, 0, out)
                self.assertTrue(filecmp.cmp(argv[-1], os.path.join(rec, name), shallow=False),
                                "%s is no longer reproduced byte for byte" % name)


if __name__ == "__main__":
    unittest.main()
