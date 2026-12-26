#!/usr/bin/env python3
"""Unit tests for the issue-#460 mismatch-model-check bench (stdlib only; no simulation, no PDK).

    python3 -I sim/subthreshold/mismatch/test_mismatch.py

Covers what the record rests on: the committed decks and requests are what `gen_mismatch.py`
emits; the flat oscillator body is the committed design netlist element for element; the three
device groups partition its MOSFETs; every request is one seeded tt / 1.80 V Monte Carlo point
and the group requests randomise exactly their group; the confidence-interval and ring
statistics agree with textbook values; and the spreads the record quotes from the two earlier
benches reproduce from the committed reports.
"""
import contextlib
import io
import json
import math
import os
import statistics
import sys
import unittest
from unittest.mock import patch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import analyze_mismatch as amod
import gen_mismatch as gen

DESIGN = gen.BASELINE


def design_elements():
    """The element lines of the committed oscillator subcircuit, continuations joined."""
    out, pending = [], []
    with open(DESIGN) as fh:
        for raw in fh:
            line = raw.rstrip("\n")
            if line.startswith("+") and pending:
                pending[-1] += " " + line[1:].strip()
                continue
            if pending:
                out.append(pending[0])
                pending = []
            s = line.strip()
            if not s or s.startswith("*") or s.startswith("."):
                continue
            pending.append(s)
    return out + pending


class Generator(unittest.TestCase):
    def test_committed_files_are_what_the_generator_emits(self):
        files = gen.all_files()
        self.assertEqual(len(files), 20)          # 2 decks + 18 requests
        for rel, text in files.items():
            with open(os.path.join(HERE, rel)) as fh:
                self.assertEqual(fh.read(), text, rel)

    def test_flat_body_is_the_design_netlist(self):
        body = gen.flat_tb().splitlines()
        self.assertTrue(all(line.startswith("*") for line in body[:4]))
        self.assertEqual(body[4:7], ["Vdd vdd 0 1.8", "Vss vss 0 0", "Ven en 0 PULSE(0 1.8 1n 100p 100p 1 2)"])
        self.assertEqual(body[7:], design_elements())
        self.assertEqual(gen.flat_tb(), gen.flat_tb())  # deterministic

    def test_groups_partition_the_mosfets(self):
        inst = gen.flat_instances()
        self.assertEqual(len(inst), 46)
        parts = {g: gen.group_instances(g) for g in ("header", "pfet", "nfet")}
        self.assertEqual([len(parts[g]) for g in ("header", "pfet", "nfet")], [14, 16, 16])
        flat = [n for g in parts for n in parts[g]]
        self.assertEqual(sorted(flat), sorted(n for n, _ in inst))
        self.assertEqual(len(set(flat)), 46)
        for g, model in gen.GROUPS.items():
            self.assertTrue(all(m == model for n, m in inst if n in parts[g]))

    def test_requests_are_one_seeded_nominal_point(self):
        for temp in gen.TEMPS:
            for group in ("full", "header", "pfet", "nfet"):
                r = gen.osc_request(temp, group)
                self.assertEqual(r["corners"], {"process": ["tt"], "supply_v": {"vdd": [1.8]}, "temperature_c": [temp]})
                mc = r["monte_carlo"]
                self.assertEqual((mc["n"], mc["seed"], mc["vary"], mc["mismatch_scale"]),
                                 (100 if group in ("full", "header") else 50, 20261105, "mismatch", 1))
                if group == "full":
                    self.assertNotIn("instances", mc)
                else:
                    self.assertEqual(mc["instances"], {"include": gen.group_instances(group)})
            d = gen.dev_request(temp)
            self.assertEqual((d["monte_carlo"]["n"], d["monte_carlo"]["seed"]), (300, 20261105))
            self.assertEqual(d["corners"]["temperature_c"], [temp])
        self.assertEqual(gen.osc_request(27, "full", n=5, scale=0)["monte_carlo"]["mismatch_scale"], 0)
        self.assertEqual(gen.dev_request(27, n=5, scale=0)["monte_carlo"]["mismatch_scale"], 0)

    def test_step_request_changes_only_the_transient_settings(self):
        full = amod.load(os.path.join(gen.REQ_DIR, "osc_mc_full_t27.request.json"))
        step = amod.load(os.path.join(gen.REQ_DIR, "osc_mc_full_t27_step10n.request.json"))
        self.assertEqual(step["monte_carlo"], {"seed": 20261105, "vary": "mismatch", "mismatch_scale": 1, "n": 100})
        self.assertEqual(step, dict(full, analysis={"kind": "tran", "args": "10n 500u"}))
        draws = amod.osc_run(27, "full")["f"]
        self.assertEqual(set(draws), set(range(50, step["monte_carlo"]["n"])))

    def test_measurement_definitions(self):
        names = [m["name"] for m in gen.dev_measurements()]
        self.assertEqual(len(names), len(set(names)))
        self.assertEqual(len(names), 11 * 6)
        by = {m["name"]: m["spice"] for m in gen.dev_measurements()}
        self.assertEqual(by["vth100n_n042"], ".meas dc vth100n_n042 find v(vg) when i(Vd_n042)=-1e-07")
        self.assertEqual(by["vth200n_h042x2"], ".meas dc vth200n_h042x2 find v(vg) when i(Vd_h042x2)=2e-07")
        for temp in gen.TEMPS:
            m = {x["name"]: x["spice"] for x in gen.osc_measurements(temp)}
            self.assertEqual(m["f_osc_hz"], ".meas tran f_osc_hz param='8/(t_b-t_a)'")
            self.assertEqual(m["t_a"], ".meas tran t_a when v(out)=0.9 rise=3")
            self.assertEqual(m["t_b"], ".meas tran t_b when v(out)=0.9 rise=11")
        self.assertEqual(gen.OSC[27][:2], ("2n 80u", 150))
        self.assertEqual(gen.OSC[-40][:2], ("5n 400u", 900))
        self.assertEqual(gen.OSC[125][:2], ("0.2n 3u", 300))

    def test_committed_step_and_window_match_the_earlier_requests(self):
        for mine, old in (("osc_mc_full_t27", "osc_mc"), ("osc_mc_full_tm40", "osc_mc_cold_long"),
                          ("osc_mc_full_t125", "osc_mc_125_fast")):
            a = amod.load(os.path.join(HERE, "requests", mine + ".request.json"))
            b = amod.load(os.path.join(HERE, "..", old + ".request.json"))
            self.assertEqual((a["analysis"], a["monte_carlo"]["seed"]), (b["analysis"], b["monte_carlo"]["seed"]))
            self.assertEqual(a["corners"]["supply_v"], b["corners"]["supply_v"])
            self.assertEqual(a["corners"]["process"], b["corners"]["process"])


class Statistics(unittest.TestCase):
    def test_chi_square_quantiles(self):
        self.assertAlmostEqual(amod.chi2_ppf(0.975, 29), 45.722, places=2)
        self.assertAlmostEqual(amod.chi2_ppf(0.025, 29), 16.047, places=2)
        self.assertAlmostEqual(amod.chi2_ppf(0.5, 100), 99.334, places=2)
        with self.assertRaises(ValueError):
            amod.chi2_ppf(1.0, 3)

    def test_sigma_interval_widths_like_the_textbook(self):
        xs = [math.exp(0.3 * math.sin(i)) for i in range(30)]
        s, lo, hi = amod.sigma_ci(xs)
        self.assertAlmostEqual(hi / s, 1.344, places=2)
        self.assertAlmostEqual(lo / s, 0.797, places=2)
        self.assertEqual(amod.sigma_ci([1.0]), amod.NAN3)

    def test_ring_average_and_its_limit(self):
        self.assertAlmostEqual(amod.lognorm_sum_sigma(0.01, draws=20000), 0.01 / math.sqrt(14), places=3)
        self.assertGreater(amod.lognorm_sum_sigma(0.8, draws=20000), 0.8 / math.sqrt(14))

    def test_bin_rule_for_edge_geometries(self):
        models = {"a.0": {"lmin": "1.0e-07", "lmax": "1.5e-07", "wmin": "1.0e-07", "wmax": "1.0e-06"},
                  "a.1": {"lmin": "1.5e-07", "lmax": "2.0e-07", "wmin": "1.0e-07", "wmax": "1.0e-06"},
                  "a.2": {"lmin": "1.0e-07", "lmax": "1.5e-07", "wmin": "1.0e-06", "wmax": "2.0e-06"}}
        order = ["a.2", "a.1", "a.0"]
        self.assertEqual(amod.bin_for(models, order, 0.15, 0.5), "a.0")     # L on the edge: lower L bin
        self.assertEqual(amod.bin_for(models, order, 0.15, 1.0), "a.0")     # W on the edge: lower W bin
        self.assertEqual(amod.bin_for(models, order, 0.18, 1.5), None)      # no bin has this W
        self.assertEqual(amod.GEOM["h042"][1:], (0.5, 0.42, 1))

    def test_ratio_interval_for_hot_pfet_current(self):
        _, report = amod.get_report("dev_mc_t125")

        def spread(device):
            values = [math.log(abs(x)) for _, x in amod.series(report, "i300_" + device)]
            return statistics.stdev(values), len(values)

        r, lo, hi = amod.ratio_ci(*spread("p084x2"), *spread("p084"))
        self.assertEqual(tuple(round(x, 3) for x in (r, lo, hi)), (0.866, 0.711, 1.054))
        self.assertGreater(lo, 1 / math.sqrt(2))
        self.assertEqual(amod.ratio_ci(2.0, 50, 0.0, 50), amod.NAN3)


class ReportChecks(unittest.TestCase):
    def test_control_requires_all_finite_measurements(self):
        request = amod.load(os.path.join(gen.REQ_DIR, "dev_mc_control0.request.json"))
        _, report = amod.get_report("dev_mc_control0")
        self.assertIn("PASS", amod.control_verdict(report, request))
        for value in (None, math.nan, math.inf):
            for corner in report["corners"]:
                for measurement in corner["measurements"]:
                    measurement["value"] = value
            self.assertIn("FAIL", amod.control_verdict(report, request))

    def test_control_rejects_missing_measurements_and_samples(self):
        request = amod.load(os.path.join(gen.REQ_DIR, "dev_mc_control0.request.json"))
        _, report = amod.get_report("dev_mc_control0")
        for corner in report["corners"]:
            corner["measurements"].pop()
        self.assertIn("FAIL", amod.control_verdict(report, request))
        _, report = amod.get_report("dev_mc_control0")
        report["corners"].pop()
        self.assertIn("FAIL", amod.control_verdict(report, request))

    def test_step_check_pairs_only_matching_draws(self):
        full = amod.osc_run(27, "full")
        with contextlib.redirect_stdout(io.StringIO()) as output:
            with patch.object(amod, "osc_run", return_value=amod.osc_run(27, "nfet")):
                self.assertIsNone(amod.step_check({"full": full}))
                self.assertIn("0 pairs", output.getvalue())
            step = amod.osc_run(27, "full")
            with patch.object(amod, "osc_run", return_value=step):
                result = amod.step_check({"full": full})
                self.assertEqual(result["n"], 50)
                self.assertEqual(result["mean"], 0)
                step["draws"][50]["mismatch_scale"] = 0
                self.assertIsNone(amod.step_check({"full": full}))
                step["draws"][50]["mismatch_scale"] = 1
                step["draws"][50]["mismatch_seed"] += 1
                self.assertIsNone(amod.step_check({"full": full}))

    def test_cold_prediction_survives_missing_header_report(self):
        _, report = amod.get_report("dev_mc_tm40")
        rows = {}
        for device in ("h042", "h042b09", "h042b13"):
            current = [math.log(abs(x)) for _, x in amod.series(report, "i300_" + device)]
            rows[device] = {"ln_i300": amod.sigma_ci(current)}
        devices = {-40: (rows,)}
        runs = {-40: {"full": amod.osc_run(-40, "full")}}
        with contextlib.redirect_stdout(io.StringIO()) as output:
            prediction = amod.md_prediction(devices, runs)[-40]
        self.assertIsNone(prediction["header"])
        self.assertIn("| 0.2321 | 0.2700 | n/a | 0.2825", output.getvalue())


class EarlierRecords(unittest.TestCase):
    """The spreads the issue quotes from the two earlier benches, recomputed from the committed reports."""

    def test_quoted_spreads_reproduce(self):
        with contextlib.redirect_stdout(io.StringIO()):
            old = amod.earlier()
        for temp, want in ((-40, 0.2827), (27, 0.134), (125, 0.0991)):
            self.assertEqual(old[temp][3], 30)
            self.assertAlmostEqual(old[temp][0], want, places=3)
            self.assertLess(old[temp][1], want)
            self.assertGreater(old[temp][2], want)
        self.assertEqual(old["sens"][3], 20)
        self.assertAlmostEqual(old["sens"][0], 0.204, places=3)


if __name__ == "__main__":
    unittest.main()
