# 2026-12-26 — off-grid interpolation error of rows 3 and 4 on the 12-point tt truth set, completed (issue #462)

**SIMULATED. Schematic-level netlists (`design/osc_bank/`), tt corner only, nominal runs with no Monte Carlo,
no layout or parasitics; ngspice-47 on the `klt sim` batch fleet, sky130A. Nothing measured. No estimate
accuracy is quoted.** This record completes `2026-12-25-offgrid-tt.md`: it re-runs the same post-processing
on the same four landed reports plus the `osc_nmos` report that the fleet had never admitted. It measures one
thing: how much of a row 3 (V) or row 4 (T) error the estimators' own interpolation between the grid points
causes, with no reading noise. Rows 3 and 4 keep their recorded FAIL verdicts (`2026-11-05-rows1-4.md`); those
are graded with noise on the 3×3 grid and nothing here re-grades them. The partial record and its four reports
are unchanged; the ss and ff extension is `2026-12-26-offgrid-ss-ff.md`.

## 1. What ran

Testbenches `sim/sensitivity/osc/tb_osc_<osc>.spice` (the committed `design/osc_bank/` rings); tt only;
requests `sim/sensitivity/requests/offgrid_tt_<osc>.json` with the same `tran` settings and window as the
`grid_<osc>.json` requests the model is built from. Reports are committed as
`sim/sensitivity/records/reports/offgrid_tt_osc_<osc>.json.gz`. Four of the five are the 2026-12-25 reports
the partial record cites, byte for byte; `osc_nmos` is new.

| Oscillator | tran | Units pass / total | Fleet job | Instance | Submitted (UTC) | Launched (UTC) | Job elapsed (s) |
|---|---|---|---|---|---|---|---|
| osc_hd | `10p 300n` | 13 / 13 | `klt-sim-5f013025d3d2` | c7i.4xlarge | 12-25 20:43 | 12-25 20:58 | 49 |
| osc_nmos | `20p 800n` | 13 / 13 | `klt-sim-e4df6eaf6f84` | m6i.4xlarge | 12-26 13:32 | 12-26 14:15 | 122 |
| osc_pmos | `50p 2.5u` | 13 / 13 | `klt-sim-9eede041d61f` | m6i.4xlarge | 12-25 22:10 | 12-25 22:11 | 72 |
| osc_wire | `50p 2.5u` | 13 / 13 | `klt-sim-d3d17d6829ba` | c7i.4xlarge | 12-25 22:04 | 12-25 22:06 | 60 |
| osc_subth | `20n 2m` | 13 / 13 | `klt-sim-6a706b0095bf` | c7i.4xlarge | 12-25 21:41 | 12-25 21:46 | 821 |

65 units, 65 passed. Points per oscillator: the four cell centres (1.71 and 1.89 V by −6.5 and 76 °C), the
two midpoints of the 1.80 V line (−6.5 and 76 °C), and off-grid V at the grid temperatures (1.71 and 1.89 V
by −40, 27 and 125 °C), plus the control cell 1.80 V / 27 °C. Frequency is `analyze.freq_from_crossings` of
the rising mid-rail crossings of `v(out)` (skip 3 edges, at least 5 cycles), as for the grid.

**Model side**: the ten reports the rows 1-4 record pins,
`sim/sensitivity/records/reports/grid_osc_{hd,nmos,pmos,wire,subth}.json.gz` and
`mc_osc_{hd,nmos,pmos,wire,subth}.json.gz` (2026-11-05; worker PDK c6d73a35, ngspice-46). Row 3's model is
the per-corner quadratic in V at each grid temperature; row 4's is the tt tensor-product quadratic referenced
to 1.80 V / 27 °C. Both are `solve.py`'s own; no new interpolation method was added.

**Environment, reported**: every truth report, the new `osc_nmos` one included, comes from a fleet worker
reporting PDK f6eeac7d and ngspice-47, where the grid reports were produced under c6d73a35 and ngspice-46.
The JSON carries both sides (`environment`, `consistent: false`). Two facts bound what that difference can do
here: (a) the control cell below reproduces the recorded grid frequency exactly (Δ ln f = 0.0) on all five
oscillators; (b) between the two open_pdks revisions the SPICE trees these decks execute were byte-identical
as installed on this host (`diff -rq`, 2026-12-25; `2026-12-25-offgrid-tt.md` section 1). The worker's own
copies are not hashed (`runner_model_inputs` is null), so (a) is the direct evidence.

## 2. Control: the grid cell 1.80 V / 27 °C, re-run

SIMULATED, tt, each oscillator's own testbench. Tolerance fixed before the runs: |Δ ln f| ≤ 0.001.

| Oscillator | f grid (MHz), 2026-11-05 | f new (MHz) | Δ ln f | Within tolerance |
|---|---|---|---|---|
| osc_hd | 641.026 | 641.026 | +0.00e+00 | yes |
| osc_nmos | 221.971 | 221.971 | +0.00e+00 | yes |
| osc_pmos | 79.3651 | 79.3651 | +0.00e+00 | yes |
| osc_wire | 75.6692 | 75.6692 | +0.00e+00 | yes |
| osc_subth | 2.84096 | 2.84096 | +0.00e+00 | yes |

All five within tolerance: `offgrid.py` exits 0 on this input set. No control is missing and none is out of
tolerance, so no result below is flagged unvalidated.

The control cell fed to the row 4 estimator (bank hd, pmos, wire, subth) gives dT = +0.0 °C; the recorded
in-sample value at this cell is 0.0 °C, so this is the run-to-run offset of the fleet jobs in °C.

## 3. Simulated against interpolated ln f, per oscillator

SIMULATED, tt, per-oscillator testbench. Error = model − simulated in ln f, written as log points (lp = 100 × Δ ln f; the relative frequency error is
100 × expm1(Δ ln f), so +55.4 lp is a model frequency 74 % above the simulated one). Row 3 has no
model at a temperature that is not a grid temperature; row 4 has no model for `osc_nmos` (its tt 1.80 V / −40
°C grid cell is missing from the pinned grid report, so the pinned model has no tt surface for it).

| Point | Osc | Edges | Unit status | ln f simulated | ln f row 3 model | ln f row 4 model | Row 3 err | Row 4 err |
|---|---|---|---|---|---|---|---|---|
| 1.71 V / -6.5 °C | hd | 172 | pass | 20.1732 | — | 20.1696 | — | -0.359 lp |
| 1.71 V / -6.5 °C | nmos | 172 | pass | 19.1928 | — | — | — | — |
| 1.71 V / -6.5 °C | pmos | 164 | pass | 18.0002 | — | 18.0010 | — | +0.080 lp |
| 1.71 V / -6.5 °C | wire | 182 | pass | 18.1057 | — | 18.1062 | — | +0.049 lp |
| 1.71 V / -6.5 °C | subth | 400 | pass | 13.3841 | — | 13.1640 | — | -22.007 lp |
| 1.71 V / 76 °C | hd | 175 | pass | 20.1892 | — | 20.1871 | — | -0.205 lp |
| 1.71 V / 76 °C | nmos | 149 | pass | 19.0488 | — | — | — | — |
| 1.71 V / 76 °C | pmos | 180 | pass | 18.0956 | — | 18.0920 | — | -0.359 lp |
| 1.71 V / 76 °C | wire | 168 | pass | 18.0257 | — | 18.0229 | — | -0.281 lp |
| 1.71 V / 76 °C | subth | 400 | pass | 15.3002 | — | 15.6499 | — | +34.963 lp |
| 1.89 V / -6.5 °C | hd | 210 | pass | 20.3730 | — | 20.3737 | — | +0.070 lp |
| 1.89 V / -6.5 °C | nmos | 206 | pass | 19.3684 | — | — | — | — |
| 1.89 V / -6.5 °C | pmos | 225 | pass | 18.3187 | — | 18.3327 | — | +1.403 lp |
| 1.89 V / -6.5 °C | wire | 210 | pass | 18.2487 | — | 18.2505 | — | +0.188 lp |
| 1.89 V / -6.5 °C | subth | 400 | pass | 13.9790 | — | 14.0505 | — | +7.154 lp |
| 1.89 V / 76 °C | hd | 207 | pass | 20.3581 | — | 20.3574 | — | -0.070 lp |
| 1.89 V / 76 °C | nmos | 175 | pass | 19.2085 | — | — | — | — |
| 1.89 V / 76 °C | pmos | 233 | pass | 18.3528 | — | 18.3581 | — | +0.524 lp |
| 1.89 V / 76 °C | wire | 187 | pass | 18.1332 | — | 18.1320 | — | -0.119 lp |
| 1.89 V / 76 °C | subth | 400 | pass | 15.7224 | — | 16.2763 | — | +55.381 lp |
| 1.80 V / -6.5 °C | hd | 191 | pass | 20.2786 | — | 20.2788 | — | +0.021 lp |
| 1.80 V / -6.5 °C | nmos | 189 | pass | 19.2851 | — | — | — | — |
| 1.80 V / -6.5 °C | pmos | 196 | pass | 18.1823 | — | 18.1763 | — | -0.599 lp |
| 1.80 V / -6.5 °C | wire | 196 | pass | 18.1825 | — | 18.1838 | — | +0.133 lp |
| 1.80 V / -6.5 °C | subth | 400 | pass | 13.7209 | — | 13.5578 | — | -16.306 lp |
| 1.80 V / 76 °C | hd | 191 | pass | 20.2786 | — | 20.2775 | — | -0.106 lp |
| 1.80 V / 76 °C | nmos | 162 | pass | 19.1329 | — | — | — | — |
| 1.80 V / 76 °C | pmos | 208 | pass | 18.2403 | — | 18.2304 | — | -0.992 lp |
| 1.80 V / 76 °C | wire | 178 | pass | 18.0842 | — | 18.0821 | — | -0.211 lp |
| 1.80 V / 76 °C | subth | 400 | pass | 15.5665 | — | 15.8716 | — | +30.506 lp |
| 1.71 V / -40 °C | hd | 170 | pass | 20.1603 | 20.1591 | 20.1591 | -0.120 lp | -0.120 lp |
| 1.71 V / -40 °C | nmos | 185 | pass | 19.2647 | — | — | — | — |
| 1.71 V / -40 °C | pmos | 157 | pass | 17.9601 | 17.9775 | 17.9775 | +1.737 lp | +1.737 lp |
| 1.71 V / -40 °C | wire | 189 | pass | 18.1423 | 18.1412 | 18.1412 | -0.113 lp | -0.113 lp |
| 1.71 V / -40 °C | subth | 156 | pass | 11.2622 | 11.3047 | 11.3047 | +4.251 lp | +4.251 lp |
| 1.71 V / 27 °C | hd | 173 | pass | 20.1817 | 20.1782 | 20.1782 | -0.356 lp | -0.356 lp |
| 1.71 V / 27 °C | nmos | 162 | pass | 19.1278 | 19.1274 | — | -0.037 lp | — |
| 1.71 V / 27 °C | pmos | 174 | pass | 18.0630 | 18.0323 | 18.0323 | -3.073 lp | -3.073 lp |
| 1.71 V / 27 °C | wire | 176 | pass | 18.0724 | 18.0718 | 18.0718 | -0.061 lp | -0.061 lp |
| 1.71 V / 27 °C | subth | 400 | pass | 14.6400 | 14.5324 | 14.5324 | -10.761 lp | -10.761 lp |
| 1.71 V / 125 °C | hd | 175 | pass | 20.1921 | 20.1920 | 20.1920 | -0.012 lp | -0.012 lp |
| 1.71 V / 125 °C | nmos | 140 | pass | 18.9856 | 18.9850 | — | -0.067 lp | — |
| 1.71 V / 125 °C | pmos | 195 | pass | 18.1777 | 18.1684 | 18.1684 | -0.932 lp | -0.932 lp |
| 1.71 V / 125 °C | wire | 160 | pass | 17.9760 | 17.9754 | 17.9754 | -0.068 lp | -0.068 lp |
| 1.71 V / 125 °C | subth | 400 | pass | 15.7230 | 15.7170 | 15.7170 | -0.602 lp | -0.602 lp |
| 1.89 V / -40 °C | hd | 211 | pass | 20.3769 | 20.3805 | 20.3805 | +0.364 lp | +0.364 lp |
| 1.89 V / -40 °C | nmos | 222 | pass | 19.4451 | — | — | — | — |
| 1.89 V / -40 °C | pmos | 225 | pass | 18.3195 | 18.3394 | 18.3394 | +1.998 lp | +1.998 lp |
| 1.89 V / -40 °C | wire | 221 | pass | 18.2995 | 18.3004 | 18.3004 | +0.086 lp | +0.086 lp |
| 1.89 V / -40 °C | subth | 400 | pass | 12.2355 | 12.2084 | 12.2084 | -2.713 lp | -2.713 lp |
| 1.89 V / 27 °C | hd | 209 | pass | 20.3681 | 20.3670 | 20.3670 | -0.106 lp | -0.106 lp |
| 1.89 V / 27 °C | nmos | 191 | pass | 19.2974 | 19.2986 | — | +0.116 lp | — |
| 1.89 V / 27 °C | pmos | 226 | pass | 18.3220 | 18.3358 | 18.3358 | +1.379 lp | +1.379 lp |
| 1.89 V / 27 °C | wire | 200 | pass | 18.2016 | 18.2017 | 18.2017 | +0.012 lp | +0.012 lp |
| 1.89 V / 27 °C | subth | 400 | pass | 15.0832 | 15.3507 | 15.3507 | +26.752 lp | +26.752 lp |
| 1.89 V / 125 °C | hd | 205 | pass | 20.3462 | 20.3481 | 20.3481 | +0.195 lp | +0.195 lp |
| 1.89 V / 125 °C | nmos | 163 | pass | 19.1345 | 19.1351 | — | +0.058 lp | — |
| 1.89 V / 125 °C | pmos | 243 | pass | 18.3938 | 18.4014 | 18.4014 | +0.766 lp | +0.766 lp |
| 1.89 V / 125 °C | wire | 174 | pass | 18.0638 | 18.0644 | 18.0644 | +0.067 lp | +0.067 lp |
| 1.89 V / 125 °C | subth | 400 | pass | 15.8104 | 16.0422 | 16.0422 | +23.185 lp | +23.185 lp |

Largest |error|: row 3 model 26.75 lp, row 4 model 55.38 lp.

Per oscillator, error in lp: osc_hd -0.36 to 0.36; osc_nmos row 3 -0.07 to +0.12 (no row 4 model);
osc_pmos -3.07 to 2.00; osc_wire -0.28 to 0.19; osc_subth -22.01 to 55.38.

`osc_nmos`, the addition of this record, is interpolated in V to within 0.12 lp at the three grid
temperatures, between `osc_hd` and `osc_pmos`. Every other number in this table is the partial record's,
unchanged: the four other reports are the same bytes. `osc_subth` remains not interpolated in T at all
(between −22 and +55 lp); its ln f against temperature is strongly curved (on the 1.80 V line the model
rises 4.63 lp per °C from −40 to 27 °C and 0.98 lp per °C from 27 to 125 °C), and a quadratic through three
points 67 and 98 °C apart cannot follow it. That is the curvature the issue anticipated; it is a property of
the model surface, not of the corner.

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

The oscillator set is the partial record's, four of five: row 4's bank is the oscillators with a complete tt
surface, and the pinned grid report has no tt 1.80 V / −40 °C frequency for `osc_nmos`, so it stays out of
this row whatever the off-grid run produced. Completing the truth set therefore leaves row 4 exactly where
the partial record put it. Where the 2.5 °C comes from is unchanged too: the estimate is carried by
`osc_wire` (81 % of the least-squares weight at the control cell; `osc_hd` 15 %, `osc_pmos` 4 %,
`osc_subth` 0.0 % on an unvalidated σ(ln f) = 0.27), whose temperature slope the model gets right but whose
midpoint it misses (`2026-12-25-offgrid-tt.md` section 4).

## 5. Noise-free dV: row 3 (V solved, T known, corner unknown) at off-grid V and grid T

SIMULATED, tt, no noise added. Joint search over corner and V on the estimator's 2 mV grid, as graded. The
oscillator set is `solve.py`'s rule for that temperature: at −40 °C only `osc_hd` and `osc_pmos` have all five
corners at all three voltages; at 27 and 125 °C it is now all five oscillators, `osc_nmos` included.

| Point | Oscillator set | V estimated (V) | dV (mV) | Corner picked | dV with tt given (mV) |
|---|---|---|---|---|---|
| 1.71 V / -40 °C | hd, pmos | 1.708 | -2 | tt | -2 |
| 1.71 V / 27 °C | hd, nmos, pmos, wire, subth | 1.712 | +2 | tt | +2 |
| 1.71 V / 125 °C | hd, nmos, pmos, wire, subth | 1.712 | +2 | tt | +2 |
| 1.89 V / -40 °C | hd, pmos | 1.884 | **-6** | tt | -6 |
| 1.89 V / 27 °C | hd, nmos, pmos, wire, subth | 1.888 | -2 | tt | -2 |
| 1.89 V / 125 °C | hd, nmos, pmos, wire, subth | 1.888 | -2 | tt | -2 |

Worst |dV| = **6 mV** at 1.89 V / −40 °C (6 of 6 points gradable). Row 3 has no model at −6.5 or 76 °C, so
the other six points carry no dV; adding T interpolation to row 3 would be a new method and is out of scope.

Adding `osc_nmos` to the 27 and 125 °C sets moves one of the four estimates: the partial record's +4 mV at
1.71 V / 27 °C (set hd, pmos, wire, subth) is +2 mV here. The other five points are the partial record's to
the millivolt, the corner picked is tt everywhere, and the corner-given diagnostic equals the joint search
at all six points. The worst error, 6 mV, is at a −40 °C point whose set did not change.

## 6. Against the recorded errors and the bounds

| Quantity | Recorded, grid points, noise-free | Off-grid, this record, noise-free | Recorded worst p99 (**with noise**) | Bounds target / fallback / stretch |
|---|---|---|---|---|
| Row 3, \|dV\| | tt: 0 mV at the six in-sample cells; 30 / 24 / 28 mV at the held-out 1.80 V cells at −40 / 27 / 125 °C (linear across the held-out point) | **6 mV** worst of 6 points | 62 mV | 20 / 50 / 10 mV |
| Row 4, \|dT\| | tt: 0 °C at all nine cells (in-sample) | **2.5 °C** worst of 12 points | 19 °C | 5 / 10 / 2 °C |

The off-grid interpolation error is 30 % of the row 3 target (60 % of the 10 mV stretch) and 50 % of the row 4
target (125 % of the 2 °C stretch). The p99 column is not like-for-like: it includes reading noise and is
shown for scale only. The recorded row 3 figure is a linear hold-out across the 1.80 V cell, not a quadratic
between two grid points, so the two are different quantities; neither is an accuracy.

ss and ff: run after this record, in `2026-12-26-offgrid-ss-ff.md`. The rule fixed with the plan was to
extend the set only if the tt interpolation error was a visible part of either budget, taken as more than one
search step of the estimator (2 mV, 0.5 °C); the tt error is 6 mV and 2.5 °C, so it is visible on both rows.

## 7. Cells without a frequency

None: 60 of 60 off-grid cells and 5 of 5 control cells gave a frequency. No value was filled in anywhere.

## 8. What this does and does not say

- It measures the interpolation error of the estimators exactly as they are built from the 2026-11-05 coarse-step grid, at tt,
  noise-free, on all five oscillators. That includes whatever the `tran` step does to each ring between grid points: the `osc_hd`
  10 ps step is known to bias and lock its period (`2026-11-05-osc-hd-step-refined.md`), and this set cannot separate that from
  model curvature. The set is too small to bound the error everywhere between the grid points; it samples twelve places.
- `osc_subth` cannot be interpolated in T by the three-point quadratic (section 3). The row 4 estimator gives this ring
  a very small weight (displayed as 0.0 %) on a mismatch σ that is still unvalidated, but not zero: re-running
  `row4_point` without it moves two of the twelve tt estimates by 0.5 °C (1.71 and 1.89 V / −6.5 °C).
- It is not an accuracy for the block. No off-grid accuracy is claimed with noise, and none for sf or fs, which were not run.
  Rows 3 and 4 keep their recorded FAIL verdicts.
- The truth runs and the model runs come from different fleet images (section 1); the control and the byte-identical SPICE
  trees are what make the comparison one of interpolation rather than of environment.

## 9. Run notes (reported, not hidden)

- The `osc_nmos` request is the partial record's, unchanged. It was submitted at 13:32 UTC on 2026-12-26 as one
  `klt sim --wait-for-capacity 5400` and admitted on the ninth capacity attempt at 14:15 UTC (2298 s of waiting):
  the fleet's shared vCPU budget was over-subscribed for the whole session, as it was the day before. No
  duplicate ran.
- The grid reports the model is built from were produced by runner klt 0.9.0; the truth reports by runner klt
  0.10.0 (client 0.10.12 for the 2026-12-25 four, 0.10.13 for `osc_nmos`). Both grade the same decks with the
  same `crossings` measurement.
- Frequency is taken from the first 400 crossings at most (`crossings.max`), as for the grid; the smallest
  cell here has 140 edges, far above the 9 the extraction needs.

## Reproduce

Post-processing of committed reports; no simulator and no PDK are needed. `offgrid.py` exits 0: every
oscillator has a control cell within tolerance. `sim/solve/test_records_reproduce.py` pins both this
command and the partial record's four-report command (which still exits 2 and still writes the same bytes).

```
R=sim/sensitivity/records/reports
python3 -I sim/solve/offgrid.py \
  $R/offgrid_tt_osc_hd.json.gz \
  $R/offgrid_tt_osc_nmos.json.gz \
  $R/offgrid_tt_osc_pmos.json.gz \
  $R/offgrid_tt_osc_wire.json.gz \
  $R/offgrid_tt_osc_subth.json.gz \
  --json out.json
cmp out.json sim/solve/records/2026-12-26-offgrid-tt.json     # identical
python3 -I sim/solve/test_offgrid.py                         # hermetic controls (synthetic surfaces)
```
