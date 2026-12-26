# 2026-12-25 — off-grid interpolation error of rows 3 and 4 on a 12-point tt truth set (issue #462) (PARTIAL: `osc_nmos` not run)

**SIMULATED. Schematic-level netlists (`design/osc_bank/`), tt corner only, nominal runs with no Monte Carlo,
no layout or parasitics; ngspice-47 on the `klt sim` batch fleet, sky130A. Nothing measured. No estimate
accuracy is quoted.** This record measures one thing: how much of a row 3 (V) or row 4 (T) error the
estimators' own interpolation between the grid points causes, with no reading noise. Rows 3 and 4 keep their
recorded FAIL verdicts (`2026-11-05-rows1-4.md`); those are graded with noise on the 3×3 grid and nothing here
re-grades them.

Why: the rows 1-4 record grades rows 3 and 4 at the nine grid points only, so interpolation error away from
the grid was untested and no between-grid accuracy could be quoted. This record simulates a small off-grid
truth set (the set, its cost and the control tolerance were written down before the runs:
`2026-12-25-offgrid-plan.md`) and compares it with the model `sim/solve/solve.py` interpolates. It answers the
roadmap's first question, what off-grid truth set is affordable: 12 points per oscillator, 65 units on the fleet (52 ran; section 1).

## 1. What ran

Testbenches `sim/sensitivity/osc/tb_osc_<osc>.spice` (the committed `design/osc_bank/` rings); tt only;
requests `sim/sensitivity/requests/offgrid_tt_<osc>.json` with the same `tran` settings and window as the
`grid_<osc>.json` requests the model is built from (so a step-size difference is not counted as interpolation
error). Reports are committed as `sim/sensitivity/records/reports/offgrid_tt_osc_<osc>.json.gz`.

| Oscillator | tran | Units pass / total | Fleet job | Instance | Submitted (UTC) | Launched (UTC) | Job elapsed (s) |
|---|---|---|---|---|---|---|---|
| osc_nmos | `20p 800n` | not run | — | — | — | never admitted (`batch_no_capacity`) | — |
| osc_hd | `10p 300n` | 13 / 13 | `klt-sim-5f013025d3d2` | c7i.4xlarge | 20:43 | 20:58 | 49 |
| osc_pmos | `50p 2.5u` | 13 / 13 | `klt-sim-9eede041d61f` | m6i.4xlarge | 22:10 | 22:11 | 72 |
| osc_wire | `50p 2.5u` | 13 / 13 | `klt-sim-d3d17d6829ba` | c7i.4xlarge | 22:04 | 22:06 | 60 |
| osc_subth | `20n 2m` | 13 / 13 | `klt-sim-6a706b0095bf` | c7i.4xlarge | 21:41 | 21:46 | 821 |

**Partial.** `osc_nmos`: its request was submitted repeatedly from 20:27 UTC with `--wait-for-capacity` and
the fleet never admitted it (shared vCPU budget, `batch_no_capacity`). Every figure below that involves
`osc_nmos` is absent and is not filled in; the row 3 sets at 27 and 125 °C are the four oscillators that did
run. `offgrid.py` exits 2 on the committed reports for that reason alone (its control cell has no frequency),
not because a control failed.


Points per oscillator: the four cell centres (1.71 and 1.89 V by −6.5 and 76 °C), the two midpoints of the
1.80 V line (−6.5 and 76 °C), and off-grid V at the grid temperatures (1.71 and 1.89 V by −40, 27 and 125 °C),
plus the control cell 1.80 V / 27 °C. Frequency is `analyze.freq_from_crossings` of the rising mid-rail
crossings of `v(out)` (skip 3 edges, at least 5 cycles), as for the grid.

**Model side**: the ten reports the rows 1-4 record pins,
`sim/sensitivity/records/reports/grid_osc_{hd,nmos,pmos,wire,subth}.json.gz` and
`mc_osc_{hd,nmos,pmos,wire,subth}.json.gz` (2026-11-05; worker PDK c6d73a35, ngspice-46). Row 3's model is the
per-corner quadratic in V at each grid temperature; row 4's is the tt tensor-product quadratic referenced to
1.80 V / 27 °C. Both are `solve.py`'s own; no new interpolation method was added.

**Environment, reported**: the fleet worker that ran the truth set reports PDK f6eeac7d and ngspice-47, where
the grid reports were produced under c6d73a35 and ngspice-46. The JSON carries both sides (`environment`,
`consistent: False`). Two facts bound what that difference can do here: (a) the control cell below reproduces
the recorded grid frequency exactly (Δ ln f = 0.0) on every oscillator that ran; (b) between the two open_pdks
revisions the SPICE trees these decks execute are byte-identical as installed on this host (`diff -rq`,
2026-12-25): `libs.tech/ngspice` (181 files), `libs.ref/sky130_fd_pr/spice` (675) and
`libs.ref/sky130_fd_sc_hd/spice` (10). The worker's own copies were not hashed (`runner_model_inputs` is null
in every report), so (a) is the direct evidence.

## 2. Control: the grid cell 1.80 V / 27 °C, re-run

SIMULATED, tt, each oscillator's own testbench. Tolerance fixed before the runs: |Δ ln f| ≤ 0.001.

| Oscillator | f grid (MHz), 2026-11-05 | f new (MHz) | Δ ln f | Within tolerance |
|---|---|---|---|---|
| osc_hd | 641.026 | 641.026 | +0.00e+00 | yes |
| osc_nmos | — | — | — | not run |
| osc_pmos | 79.3651 | 79.3651 | +0.00e+00 | yes |
| osc_wire | 75.6692 | 75.6692 | +0.00e+00 | yes |
| osc_subth | 2.84096 | 2.84096 | +0.00e+00 | yes |

The control cell fed to the row 4 estimator (bank hd, pmos, wire, subth) gives dT = +0.0 °C; the recorded
in-sample value at this cell is 0.0 °C, so this is the run-to-run offset of the new fleet jobs in °C.

## 3. Simulated against interpolated ln f, per oscillator

SIMULATED, tt, per-oscillator testbench. Error = model − simulated, in % of f (100 × Δ ln f). Row 3 has no
model at a temperature that is not a grid temperature; row 4 has no model for `osc_nmos` (its tt 1.80 V / −40
°C grid cell is missing).

| Point | Osc | Edges | Unit status | ln f simulated | ln f row 3 model | ln f row 4 model | Row 3 err | Row 4 err |
|---|---|---|---|---|---|---|---|---|
| 1.71 V / -6.5 °C | hd | 172 | pass | 20.1732 | — | 20.1696 | — | -0.359 % |
| 1.71 V / -6.5 °C | nmos | 0 | not in the reports | — | — | — | — | — |
| 1.71 V / -6.5 °C | pmos | 164 | pass | 18.0002 | — | 18.0010 | — | +0.080 % |
| 1.71 V / -6.5 °C | wire | 182 | pass | 18.1057 | — | 18.1062 | — | +0.049 % |
| 1.71 V / -6.5 °C | subth | 400 | pass | 13.3841 | — | 13.1640 | — | -22.007 % |
| 1.71 V / 76 °C | hd | 175 | pass | 20.1892 | — | 20.1871 | — | -0.205 % |
| 1.71 V / 76 °C | nmos | 0 | not in the reports | — | — | — | — | — |
| 1.71 V / 76 °C | pmos | 180 | pass | 18.0956 | — | 18.0920 | — | -0.359 % |
| 1.71 V / 76 °C | wire | 168 | pass | 18.0257 | — | 18.0229 | — | -0.281 % |
| 1.71 V / 76 °C | subth | 400 | pass | 15.3002 | — | 15.6499 | — | +34.963 % |
| 1.89 V / -6.5 °C | hd | 210 | pass | 20.3730 | — | 20.3737 | — | +0.070 % |
| 1.89 V / -6.5 °C | nmos | 0 | not in the reports | — | — | — | — | — |
| 1.89 V / -6.5 °C | pmos | 225 | pass | 18.3187 | — | 18.3327 | — | +1.403 % |
| 1.89 V / -6.5 °C | wire | 210 | pass | 18.2487 | — | 18.2505 | — | +0.188 % |
| 1.89 V / -6.5 °C | subth | 400 | pass | 13.9790 | — | 14.0505 | — | +7.154 % |
| 1.89 V / 76 °C | hd | 207 | pass | 20.3581 | — | 20.3574 | — | -0.070 % |
| 1.89 V / 76 °C | nmos | 0 | not in the reports | — | — | — | — | — |
| 1.89 V / 76 °C | pmos | 233 | pass | 18.3528 | — | 18.3581 | — | +0.524 % |
| 1.89 V / 76 °C | wire | 187 | pass | 18.1332 | — | 18.1320 | — | -0.119 % |
| 1.89 V / 76 °C | subth | 400 | pass | 15.7224 | — | 16.2763 | — | +55.381 % |
| 1.80 V / -6.5 °C | hd | 191 | pass | 20.2786 | — | 20.2788 | — | +0.021 % |
| 1.80 V / -6.5 °C | nmos | 0 | not in the reports | — | — | — | — | — |
| 1.80 V / -6.5 °C | pmos | 196 | pass | 18.1823 | — | 18.1763 | — | -0.599 % |
| 1.80 V / -6.5 °C | wire | 196 | pass | 18.1825 | — | 18.1838 | — | +0.133 % |
| 1.80 V / -6.5 °C | subth | 400 | pass | 13.7209 | — | 13.5578 | — | -16.306 % |
| 1.80 V / 76 °C | hd | 191 | pass | 20.2786 | — | 20.2775 | — | -0.106 % |
| 1.80 V / 76 °C | nmos | 0 | not in the reports | — | — | — | — | — |
| 1.80 V / 76 °C | pmos | 208 | pass | 18.2403 | — | 18.2304 | — | -0.992 % |
| 1.80 V / 76 °C | wire | 178 | pass | 18.0842 | — | 18.0821 | — | -0.211 % |
| 1.80 V / 76 °C | subth | 400 | pass | 15.5665 | — | 15.8716 | — | +30.506 % |
| 1.71 V / -40 °C | hd | 170 | pass | 20.1603 | 20.1591 | 20.1591 | -0.120 % | -0.120 % |
| 1.71 V / -40 °C | nmos | 0 | not in the reports | — | — | — | — | — |
| 1.71 V / -40 °C | pmos | 157 | pass | 17.9601 | 17.9775 | 17.9775 | +1.737 % | +1.737 % |
| 1.71 V / -40 °C | wire | 189 | pass | 18.1423 | 18.1412 | 18.1412 | -0.113 % | -0.113 % |
| 1.71 V / -40 °C | subth | 156 | pass | 11.2622 | 11.3047 | 11.3047 | +4.251 % | +4.251 % |
| 1.71 V / 27 °C | hd | 173 | pass | 20.1817 | 20.1782 | 20.1782 | -0.356 % | -0.356 % |
| 1.71 V / 27 °C | nmos | 0 | not in the reports | — | 19.1274 | — | — | — |
| 1.71 V / 27 °C | pmos | 174 | pass | 18.0630 | 18.0323 | 18.0323 | -3.073 % | -3.073 % |
| 1.71 V / 27 °C | wire | 176 | pass | 18.0724 | 18.0718 | 18.0718 | -0.061 % | -0.061 % |
| 1.71 V / 27 °C | subth | 400 | pass | 14.6400 | 14.5324 | 14.5324 | -10.761 % | -10.761 % |
| 1.71 V / 125 °C | hd | 175 | pass | 20.1921 | 20.1920 | 20.1920 | -0.012 % | -0.012 % |
| 1.71 V / 125 °C | nmos | 0 | not in the reports | — | 18.9850 | — | — | — |
| 1.71 V / 125 °C | pmos | 195 | pass | 18.1777 | 18.1684 | 18.1684 | -0.932 % | -0.932 % |
| 1.71 V / 125 °C | wire | 160 | pass | 17.9760 | 17.9754 | 17.9754 | -0.068 % | -0.068 % |
| 1.71 V / 125 °C | subth | 400 | pass | 15.7230 | 15.7170 | 15.7170 | -0.602 % | -0.602 % |
| 1.89 V / -40 °C | hd | 211 | pass | 20.3769 | 20.3805 | 20.3805 | +0.364 % | +0.364 % |
| 1.89 V / -40 °C | nmos | 0 | not in the reports | — | — | — | — | — |
| 1.89 V / -40 °C | pmos | 225 | pass | 18.3195 | 18.3394 | 18.3394 | +1.998 % | +1.998 % |
| 1.89 V / -40 °C | wire | 221 | pass | 18.2995 | 18.3004 | 18.3004 | +0.086 % | +0.086 % |
| 1.89 V / -40 °C | subth | 400 | pass | 12.2355 | 12.2084 | 12.2084 | -2.713 % | -2.713 % |
| 1.89 V / 27 °C | hd | 209 | pass | 20.3681 | 20.3670 | 20.3670 | -0.106 % | -0.106 % |
| 1.89 V / 27 °C | nmos | 0 | not in the reports | — | 19.2986 | — | — | — |
| 1.89 V / 27 °C | pmos | 226 | pass | 18.3220 | 18.3358 | 18.3358 | +1.379 % | +1.379 % |
| 1.89 V / 27 °C | wire | 200 | pass | 18.2016 | 18.2017 | 18.2017 | +0.012 % | +0.012 % |
| 1.89 V / 27 °C | subth | 400 | pass | 15.0832 | 15.3507 | 15.3507 | +26.752 % | +26.752 % |
| 1.89 V / 125 °C | hd | 205 | pass | 20.3462 | 20.3481 | 20.3481 | +0.195 % | +0.195 % |
| 1.89 V / 125 °C | nmos | 0 | not in the reports | — | 19.1351 | — | — | — |
| 1.89 V / 125 °C | pmos | 243 | pass | 18.3938 | 18.4014 | 18.4014 | +0.766 % | +0.766 % |
| 1.89 V / 125 °C | wire | 174 | pass | 18.0638 | 18.0644 | 18.0644 | +0.067 % | +0.067 % |
| 1.89 V / 125 °C | subth | 400 | pass | 15.8104 | 16.0422 | 16.0422 | +23.185 % | +23.185 % |

Largest |error|: row 3 model 26.75 %, row 4 model 55.38 % of f.

Per oscillator, error in % of f: osc_hd -0.36 to 0.36; osc_nmos —; osc_pmos -3.07 to 2.00; osc_wire -0.28 to
0.19; osc_subth -22.01 to 55.38.

The three other rings that ran are interpolated to within 3.1 % of f (`osc_pmos` is the worst of them); `osc_hd` and
`osc_wire`, which carry the estimates, to within 0.36 % and 0.28 %. `osc_subth` is not interpolated in T at
all: between −22 % and +55 % of f. Its ln f against temperature is strongly curved (on the 1.80 V line the
model rises 4.63 % per °C from −40 to 27 °C and 0.98 % per °C from 27 to 125 °C), and a quadratic through
three points 67 and 98 °C apart cannot follow it. That is the curvature the issue anticipated; it is a
property of the model surface, not of the corner.

## 4. Noise-free dT: row 4 (T solved, V known) at each point

SIMULATED, tt, no noise added to the simulated frequencies. The estimators' own weights are kept (reading
noise = counter quantization at the simulated frequency + the pooled mismatch σ(ln f)), so this is the
interpolation error alone, on the estimator's 0.5 °C search grid.

| Point | Oscillator set | T estimated (°C) | dT (°C) |
|---|---|---|---|
| 1.71 V / -6.5 °C | hd, pmos, wire, subth | -5.5 | +1.0 |
| 1.71 V / 76 °C | hd, pmos, wire, subth | 73.5 | **-2.5** |
| 1.89 V / -6.5 °C | hd, pmos, wire, subth | -5.5 | +1.0 |
| 1.89 V / 76 °C | hd, pmos, wire, subth | 75 | -1.0 |
| 1.80 V / -6.5 °C | hd, pmos, wire, subth | -5.5 | +1.0 |
| 1.80 V / 76 °C | hd, pmos, wire, subth | 74.5 | -1.5 |
| 1.71 V / -40 °C | hd, pmos, wire, subth | -41.5 | -1.5 |
| 1.71 V / 27 °C | hd, pmos, wire, subth | 28 | +1.0 |
| 1.71 V / 125 °C | hd, pmos, wire, subth | 125 | +0.0 |
| 1.89 V / -40 °C | hd, pmos, wire, subth | -39 | +1.0 |
| 1.89 V / 27 °C | hd, pmos, wire, subth | 27 | +0.0 |
| 1.89 V / 125 °C | hd, pmos, wire, subth | 125.5 | +0.5 |

Worst |dT| = **2.5 °C** at 1.71 V / 76 °C (12 of 12 points gradable).

Where it comes from: the row 4 estimate is carried by `osc_wire`, which holds 81 % of the least-squares weight
at the control cell (`osc_hd` 15 %, `osc_pmos` 4 %, `osc_subth` 0.0 %, because its unvalidated σ(ln f) = 0.27
makes it nearly weightless), and `osc_wire` is the ring whose temperature slope the model gets right but whose
midpoint it misses: its −0.28 % error at 1.71 V / 76 °C against a model slope of about −0.12 % per °C is the
−2.5 °C there. Scale of the control tolerance: a common +0.1 % offset of the truth frequencies would read as
−1.0 °C through this estimator (`row4_point` on the control frequencies × 1.001, hand calculation), so the
tolerance alone is worth a third of the worst dT here; the offset actually measured is 0.0 on every
oscillator that ran.

## 5. Noise-free dV: row 3 (V solved, T known, corner unknown) at off-grid V and grid T

SIMULATED, tt, no noise added. Joint search over corner and V on the estimator's 2 mV grid, as graded. The
oscillator set is `solve.py`'s rule for that temperature: at −40 °C only `osc_hd` and `osc_pmos` have all five
corners at all three voltages.

| Point | Oscillator set | V estimated (V) | dV (mV) | Corner picked | dV with tt given (mV) |
|---|---|---|---|---|---|
| 1.71 V / -40 °C | hd, pmos | 1.708 | -2 | tt | -2 |
| 1.71 V / 27 °C | hd, pmos, wire, subth | 1.714 | +4 | tt | +4 |
| 1.71 V / 125 °C | hd, pmos, wire, subth | 1.712 | +2 | tt | +2 |
| 1.89 V / -40 °C | hd, pmos | 1.884 | -6 | tt | -6 |
| 1.89 V / 27 °C | hd, pmos, wire, subth | 1.888 | -2 | tt | -2 |
| 1.89 V / 125 °C | hd, pmos, wire, subth | 1.888 | -2 | tt | -2 |

Worst |dV| = **6 mV** at 1.89 V / −40 °C (6 of 6 points gradable). Row 3 has no model at −6.5 or 76 °C, so the
other six points carry no dV; adding T interpolation to row 3 would be a new method and is out of scope.

## 6. Against the recorded errors and the bounds

| Quantity | Recorded, grid points, noise-free | Off-grid, this record, noise-free | Recorded worst p99 (**with noise**) | Bounds target / fallback / stretch |
|---|---|---|---|---|
| Row 3, \|dV\| | tt: 0 mV at the six in-sample cells; 30 mV at the three held-out 1.80 V cells (linear across the held-out point) | **6 mV** worst of 6 points | 62 mV | 20 / 50 / 10 mV |
| Row 4, \|dT\| | tt: 0 °C at all nine cells (in-sample) | **2.5 °C** worst of 12 points | 19 °C | 5 / 10 / 2 °C |

The off-grid interpolation error is 30 % of the row 3 target (60 % of the 10 mV stretch) and 50 % of the row 4
target (125 % of the 2 °C stretch). The p99 column is not like-for-like: it includes reading noise and is
shown for scale only.

ss and ff: **not run in this record, and warranted.** The rule fixed with the plan was to extend the set to ss
and ff only if the tt interpolation error is a visible part of the row 3 or row 4 budget, taken as more than
one search step of the estimator (2 mV, 0.5 °C; a tenth of each target). The tt error is 6 mV and 2.5 °C, so
it is visible on both rows. For row 3 the extension measures something new: its model is a quadratic per
corner, so the V curvature is each corner's own. For row 4 the model is the tt surface for every die, so the
interpolation error is the one measured here whatever the corner; ss and ff off-grid points would show how it
combines with the corner offset. Two corners × 12 points × 5 oscillators = 120 more units. The fleet was over
its shared vCPU budget for this session and the tt set alone took the session, so this record claims nothing
for ss, sf, fs or ff.

## 7. Cells without a frequency

- osc_nmos at all twelve points: not in the reports, because its request was never run (section 1). Not
  filled in; the JSON lists every cell.

## 8. What this does and does not say

- It measures the interpolation error of the estimators exactly as they are built from the 2026-11-05 coarse-step grid, at tt,
  noise-free. That includes whatever the `tran` step does to each ring between grid points: the `osc_hd` 10 ps step is known
  to bias and lock its period (`2026-11-05-osc-hd-step-refined.md`), and this set cannot separate that from model curvature.
  The set is too small to bound the error everywhere between the grid points; it samples twelve places.
- `osc_subth` cannot be interpolated in T by the three-point quadratic (section 3). That barely reaches the row 4 estimate
  only because the estimator weights this ring at 0.0 %, on a mismatch σ that is still unvalidated; the estimate's
  insensitivity to that curvature rests on that σ.
- It is not an accuracy for the block. No off-grid accuracy is claimed for ss, sf, fs or ff, which were not run, nor
  anywhere for `osc_nmos`, and none with noise. Rows 3 and 4 keep their recorded FAIL verdicts.
- The truth runs and the model runs come from different fleet images (section 1); the control and the byte-identical SPICE
  trees are what make the comparison one of interpolation rather than of environment.

## 9. Run notes (reported, not hidden)

- The fleet was over its shared vCPU budget for most of this session: every launch was refused `batch_no_capacity`
  until a slot appeared. The five requests went in at 20:27 UTC as one `--batch-set --wait-for-capacity 600`; when its
  capacity waits ran out it was replaced by one blocking run per request, each holding a single job id under
  `--wait-for-capacity 7200`. Submit and launch times are in the table. The queued jobs the first invocation left behind
  were cancelled with `klt sim --cancel`, so no duplicate ran. `osc_subth` is the slow one: one unit (`tt/1.890V/125C`)
  took 746 s of its 821 s job. `osc_nmos` was still queued, refused for
  capacity, when this record was closed.
- The grid reports the model is built from were produced by runner klt 0.9.0; the truth reports by runner klt 0.10.0. Both
  grade the same decks with the same `crossings` measurement.
- Frequency is taken from the first 400 crossings at most (`crossings.max`), as for the grid; the smallest cell here
  has 156 edges, far above the 9 the extraction needs.

## Reproduce

Post-processing of committed reports; no simulator and no PDK are needed. `offgrid.py` exits 2 here, because
`osc_nmos` has no control cell; 0 once every oscillator has run.


```
R=sim/sensitivity/records/reports
python3 -I sim/solve/offgrid.py \
  $R/offgrid_tt_osc_hd.json.gz \
  $R/offgrid_tt_osc_pmos.json.gz \
  $R/offgrid_tt_osc_wire.json.gz \
  $R/offgrid_tt_osc_subth.json.gz \
  --json out.json
cmp out.json sim/solve/records/2026-12-25-offgrid-tt.json     # identical
python3 -I sim/solve/test_offgrid.py                         # hermetic controls (synthetic surfaces)
```
